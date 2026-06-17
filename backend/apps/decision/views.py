from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db import transaction
from django.utils import timezone
from .models import Decision, OperationResult
from .serializers import DecisionSerializer, DecisionSubmitSerializer, OperationResultSerializer
from apps.simulation.models import Round, Simulation, TeamRoundStatus
from apps.classroom.models import Team


class IsTeamMemberOrTeacher(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if request.user.is_teacher or request.user.is_staff:
            return True
        team_id = request.data.get('team_id') or request.query_params.get('team_id')
        if team_id:
            return Team.objects.filter(id=team_id, members__student=request.user).exists()
        return True


class DecisionViewSet(viewsets.ModelViewSet):
    queryset = Decision.objects.all()
    serializer_class = DecisionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'submit']:
            return [IsTeamMemberOrTeacher()]
        return super().get_permissions()

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        simulation_id = self.request.query_params.get('simulation_id')
        round_id = self.request.query_params.get('round_id')
        team_id = self.request.query_params.get('team_id')

        if simulation_id:
            qs = qs.filter(round__simulation_id=simulation_id)
        if round_id:
            qs = qs.filter(round_id=round_id)
        if team_id:
            qs = qs.filter(team_id=team_id)

        if user.is_student:
            qs = qs.filter(team__members__student=user).distinct()
        elif user.is_teacher and not user.is_staff:
            qs = qs.filter(team__class_obj__teacher=user)

        return qs

    @action(detail=False, methods=['post'])
    @transaction.atomic
    def submit(self, request):
        serializer = DecisionSubmitSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        round_obj = Round.objects.get(id=data['round_id'])
        team = Team.objects.get(id=data['team_id'])

        if request.user.is_student:
            if not team.members.filter(student=request.user).exists():
                return Response({'error': '您不是该团队成员'}, status=status.HTTP_403_FORBIDDEN)

        simulation = round_obj.simulation
        if not simulation.can_submit_decision:
            return Response({'error': '当前无法提交决策'}, status=status.HTTP_400_BAD_REQUEST)

        if round_obj.is_processed:
            return Response({'error': '该回合已结算，无法修改决策'}, status=status.HTTP_400_BAD_REQUEST)

        decision, created = Decision.objects.update_or_create(
            team=team,
            round=round_obj,
            defaults={
                'price': data['price'],
                'advertising': data['advertising'],
                'service_investment': data['service_investment'],
                'staff_training': data['staff_training'],
                'facility_upgrade': data['facility_upgrade'],
                'remarks': data.get('remarks', ''),
                'submitted_by': request.user,
                'submitted_at': timezone.now(),
                'is_final': True
            }
        )

        TeamRoundStatus.objects.update_or_create(
            team=team,
            round=round_obj,
            defaults={'has_submitted': True, 'submitted_at': timezone.now()}
        )

        return Response({
            'message': '决策提交成功',
            'decision': DecisionSerializer(decision).data,
            'is_new': created
        }, status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'])
    def my_decision(self, request):
        team_id = request.query_params.get('team_id')
        round_id = request.query_params.get('round_id')

        if not team_id or not round_id:
            return Response({'error': '需要team_id和round_id参数'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            decision = Decision.objects.get(team_id=team_id, round_id=round_id)
            serializer = self.get_serializer(decision)
            return Response(serializer.data)
        except Decision.DoesNotExist:
            return Response(None)

    @action(detail=False, methods=['get'])
    def team_decisions(self, request):
        team_id = request.query_params.get('team_id')
        if not team_id:
            return Response({'error': '需要team_id参数'}, status=status.HTTP_400_BAD_REQUEST)

        decisions = Decision.objects.filter(
            team_id=team_id
        ).select_related('round').order_by('round__round_number')
        serializer = self.get_serializer(decisions, many=True)
        return Response(serializer.data)


class OperationResultViewSet(viewsets.ModelViewSet):
    queryset = OperationResult.objects.all()
    serializer_class = OperationResultSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['get', 'head']

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        simulation_id = self.request.query_params.get('simulation_id')
        round_id = self.request.query_params.get('round_id')
        team_id = self.request.query_params.get('team_id')

        if simulation_id:
            qs = qs.filter(round__simulation_id=simulation_id)
        if round_id:
            qs = qs.filter(round_id=round_id)
        if team_id:
            qs = qs.filter(team_id=team_id)

        if user.is_student:
            qs = qs.filter(team__members__student=user).distinct()
        elif user.is_teacher and not user.is_staff:
            qs = qs.filter(team__class_obj__teacher=user)

        return qs

    @action(detail=False, methods=['get'])
    def my_results(self, request):
        team_id = request.query_params.get('team_id')
        if not team_id:
            return Response({'error': '需要team_id参数'}, status=status.HTTP_400_BAD_REQUEST)

        results = self.get_queryset().filter(
            team_id=team_id
        ).select_related('round').order_by('round__round_number')
        serializer = self.get_serializer(results, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def round_results(self, request):
        round_id = request.query_params.get('round_id')
        if not round_id:
            return Response({'error': '需要round_id参数'}, status=status.HTTP_400_BAD_REQUEST)

        results = self.get_queryset().filter(
            round_id=round_id
        ).select_related('team').order_by('-net_profit')
        serializer = self.get_serializer(results, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def comparison(self, request):
        simulation_id = request.query_params.get('simulation_id')
        if not simulation_id:
            return Response({'error': '需要simulation_id参数'}, status=status.HTTP_400_BAD_REQUEST)

        simulation = Simulation.objects.get(id=simulation_id)
        teams = Team.objects.filter(class_obj=simulation.class_obj)

        comparison_data = []
        for team in teams:
            results = OperationResult.objects.filter(
                team=team,
                round__simulation=simulation
            ).select_related('round').order_by('round__round_number')

            team_data = {
                'team_id': team.id,
                'team_name': team.name,
                'rounds': []
            }

            for result in results:
                team_data['rounds'].append({
                    'round_number': result.round.round_number,
                    'net_profit': float(result.net_profit),
                    'market_share': result.market_share,
                    'customer_satisfaction': result.customer_satisfaction,
                    'occupancy_rate': result.occupancy_rate
                })

            comparison_data.append(team_data)

        return Response(comparison_data)
