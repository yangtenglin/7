from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db import transaction
from .models import Course, Class, Enrollment, Team
from .serializers import (
    CourseSerializer, ClassSerializer, TeamSerializer, EnrollmentSerializer,
    EnrollmentCreateSerializer, TeamCreateSerializer
)


class IsTeacherOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (request.user.is_teacher or request.user.is_staff)


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsTeacherOrAdmin()]
        return super().get_permissions()

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_student:
            return qs.filter(classes__enrollments__student=user).distinct()
        if user.is_teacher and not user.is_staff:
            return qs.filter(teacher=user)
        return qs

    def perform_create(self, serializer):
        serializer.save(teacher=self.request.user)


class ClassViewSet(viewsets.ModelViewSet):
    queryset = Class.objects.all()
    serializer_class = ClassSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsTeacherOrAdmin()]
        return super().get_permissions()

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_student:
            return qs.filter(enrollments__student=user).distinct()
        if user.is_teacher and not user.is_staff:
            return qs.filter(teacher=user)
        return qs

    def perform_create(self, serializer):
        serializer.save(teacher=self.request.user)

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def enroll_students(self, request, pk=None):
        class_obj = self.get_object()
        serializer = EnrollmentCreateSerializer(data=request.data)
        if serializer.is_valid():
            students = serializer.validated_data['student_ids']
            class_id = serializer.validated_data['class_id']
            created = []
            existed = []
            for student in students:
                enrollment, is_created = Enrollment.objects.get_or_create(
                    student=student,
                    class_obj=class_obj,
                    defaults={'status': 'active'}
                )
                if is_created:
                    created.append(enrollment)
                else:
                    existed.append(enrollment)
            return Response({
                'message': f'成功添加{len(created)}名学生，{len(existed)}名学生已存在',
                'created_count': len(created),
                'existed_count': len(existed)
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'])
    def students(self, request, pk=None):
        class_obj = self.get_object()
        enrollments = class_obj.enrollments.select_related('student', 'team').all()
        serializer = EnrollmentSerializer(enrollments, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def teams(self, request, pk=None):
        class_obj = self.get_object()
        teams = class_obj.teams.prefetch_related('members__student').all()
        serializer = TeamSerializer(teams, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def auto_group(self, request, pk=None):
        class_obj = self.get_object()
        enrollments = class_obj.enrollments.filter(team__isnull=True).select_related('student')
        students = list(enrollments)
        team_size = class_obj.students_per_team
        teams = []

        Team.objects.filter(class_obj=class_obj).delete()

        for i in range(0, len(students), team_size):
            team_students = students[i:i + team_size]
            team_name = f'第{i // team_size + 1}组'
            team = Team.objects.create(
                name=team_name,
                class_obj=class_obj,
                leader=team_students[0].student if team_students else None
            )
            for enrollment in team_students:
                enrollment.team = team
                enrollment.save()
            teams.append(team)

        serializer = TeamSerializer(teams, many=True)
        return Response({
            'message': f'成功创建{len(teams)}个团队，共{len(students)}名学生',
            'teams': serializer.data
        }, status=status.HTTP_200_OK)


class TeamViewSet(viewsets.ModelViewSet):
    queryset = Team.objects.all()
    serializer_class = TeamSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsTeacherOrAdmin()]
        return super().get_permissions()

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_student:
            return qs.filter(members__student=user).distinct()
        if user.is_teacher and not user.is_staff:
            return qs.filter(class_obj__teacher=user)
        return qs

    @action(detail=False, methods=['post'])
    @transaction.atomic
    def create_team(self, request):
        serializer = TeamCreateSerializer(data=request.data)
        if serializer.is_valid():
            class_obj = serializer.validated_data['class_id']
            leader = serializer.validated_data.get('leader_id')
            members = serializer.validated_data['member_ids']
            name = serializer.validated_data['name']
            slogan = serializer.validated_data.get('slogan', '')

            team = Team.objects.create(
                name=name,
                class_obj=class_obj,
                leader=leader,
                slogan=slogan
            )

            for student in members:
                Enrollment.objects.filter(
                    student=student,
                    class_obj=class_obj
                ).update(team=team)

            if leader:
                Enrollment.objects.filter(
                    student=leader,
                    class_obj=class_obj
                ).update(team=team)

            serializer = self.get_serializer(team)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def add_members(self, request, pk=None):
        team = self.get_object()
        student_ids = request.data.get('student_ids', [])
        from apps.accounts.models import User
        students = User.objects.filter(id__in=student_ids, role='student')
        updated = Enrollment.objects.filter(
            student__in=students,
            class_obj=team.class_obj
        ).update(team=team)
        return Response({
            'message': f'成功添加{updated}名成员到团队',
            'added_count': updated
        })

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def remove_member(self, request, pk=None):
        team = self.get_object()
        student_id = request.data.get('student_id')
        updated = Enrollment.objects.filter(
            student_id=student_id,
            class_obj=team.class_obj,
            team=team
        ).update(team=None)
        return Response({
            'message': f'成功移除{updated}名成员',
            'removed_count': updated
        })


class EnrollmentViewSet(viewsets.ModelViewSet):
    queryset = Enrollment.objects.all()
    serializer_class = EnrollmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsTeacherOrAdmin()]
        return super().get_permissions()

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_student:
            return qs.filter(student=user)
        if user.is_teacher and not user.is_staff:
            return qs.filter(class_obj__teacher=user)
        return qs
