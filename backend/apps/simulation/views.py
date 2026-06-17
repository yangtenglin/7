from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db import transaction
from datetime import timedelta
from django.utils import timezone
from .models import SimulationConfig, Simulation, Round, MarketCondition, TeamRoundStatus
from .serializers import (
    SimulationConfigSerializer, SimulationSerializer,
    RoundSerializer, TeamRoundStatusSerializer
)
from utils.simulation_engine import HotelSimulationEngine
from apps.classroom.models import Class


class IsTeacherOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (request.user.is_teacher or request.user.is_staff)


class SimulationConfigViewSet(viewsets.ModelViewSet):
    queryset = SimulationConfig.objects.all()
    serializer_class = SimulationConfigSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsTeacherOrAdmin()]
        return super().get_permissions()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class SimulationViewSet(viewsets.ModelViewSet):
    queryset = Simulation.objects.all()
    serializer_class = SimulationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsTeacherOrAdmin()]
        return super().get_permissions()

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_student:
            return qs.filter(class_obj__enrollments__student=user).distinct()
        if user.is_teacher and not user.is_staff:
            return qs.filter(class_obj__teacher=user)
        return qs

    def perform_create(self, serializer):
        serializer.save()

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def start(self, request, pk=None):
        simulation = self.get_object()
        if simulation.status != 'draft':
            return Response({'error': '该模拟已开始或已完成'}, status=status.HTTP_400_BAD_REQUEST)

        simulation.start()

        engine = HotelSimulationEngine(simulation.id)
        engine.initialize_team_statuses()

        return Response({
            'message': '模拟已开始',
            'simulation': SimulationSerializer(simulation).data
        })

    @action(detail=True, methods=['post'])
    def pause(self, request, pk=None):
        simulation = self.get_object()
        if simulation.status != 'in_progress':
            return Response({'error': '该模拟未在进行中'}, status=status.HTTP_400_BAD_REQUEST)
        simulation.pause()
        return Response({'message': '模拟已暂停'})

    @action(detail=True, methods=['post'])
    def resume(self, request, pk=None):
        simulation = self.get_object()
        if simulation.status != 'paused':
            return Response({'error': '该模拟未暂停'}, status=status.HTTP_400_BAD_REQUEST)
        simulation.resume()
        return Response({'message': '模拟已继续'})

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def process_round(self, request, pk=None):
        simulation = self.get_object()
        if simulation.status != 'in_progress':
            return Response({'error': '该模拟未在进行中'}, status=status.HTTP_400_BAD_REQUEST)

        engine = HotelSimulationEngine(simulation.id)
        result = engine.process_round()

        if 'error' in result:
            return Response(result, status=status.HTTP_400_BAD_REQUEST)

        has_more = simulation.next_round()

        return Response({
            **result,
            'has_more_rounds': has_more,
            'next_round': simulation.current_round if has_more else None
        })

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def process_all(self, request, pk=None):
        simulation = self.get_object()
        engine = HotelSimulationEngine(simulation.id)
        results = engine.process_all_rounds()
        return Response({
            'message': '所有回合已处理完成',
            'rounds_processed': len(results)
        })

    @action(detail=True, methods=['post'])
    def set_deadline(self, request, pk=None):
        simulation = self.get_object()
        hours = int(request.data.get('hours', 24))
        simulation.decision_deadline = timezone.now() + timedelta(hours=hours)
        simulation.save()
        return Response({
            'message': f'决策截止时间已设为{hours}小时后',
            'deadline': simulation.decision_deadline
        })

    @action(detail=True, methods=['get'])
    def rounds(self, request, pk=None):
        simulation = self.get_object()
        rounds = simulation.rounds.all().order_by('round_number')
        serializer = RoundSerializer(rounds, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def current_round(self, request, pk=None):
        simulation = self.get_object()
        round_obj = simulation.rounds.filter(round_number=simulation.current_round).first()
        if round_obj:
            serializer = RoundSerializer(round_obj)
            return Response(serializer.data)
        return Response({'round_number': simulation.current_round})

    @action(detail=True, methods=['get'])
    def team_statuses(self, request, pk=None):
        simulation = self.get_object()
        round_number = request.query_params.get('round', simulation.current_round)
        statuses = TeamRoundStatus.objects.filter(
            round__simulation=simulation,
            round__round_number=round_number
        ).select_related('team', 'round')
        serializer = TeamRoundStatusSerializer(statuses, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def my_simulations(self, request):
        user = request.user
        if user.is_student:
            simulations = Simulation.objects.filter(
                class_obj__enrollments__student=user
            ).distinct()
        elif user.is_teacher:
            simulations = Simulation.objects.filter(
                class_obj__teacher=user
            ).distinct()
        else:
            simulations = self.get_queryset()
        serializer = self.get_serializer(simulations, many=True)
        return Response(serializer.data)


class RoundViewSet(viewsets.ModelViewSet):
    queryset = Round.objects.all()
    serializer_class = RoundSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['get', 'head']

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_student:
            return qs.filter(simulation__class_obj__enrollments__student=user).distinct()
        if user.is_teacher and not user.is_staff:
            return qs.filter(simulation__class_obj__teacher=user)
        return qs


class TeamRoundStatusViewSet(viewsets.ModelViewSet):
    queryset = TeamRoundStatus.objects.all()
    serializer_class = TeamRoundStatusSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['get', 'head']

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_student:
            return qs.filter(team__members__student=user).distinct()
        if user.is_teacher and not user.is_staff:
            return qs.filter(team__class_obj__teacher=user)
        return qs
