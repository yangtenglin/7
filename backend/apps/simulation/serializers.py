from rest_framework import serializers
from .models import SimulationConfig, Simulation, Round, MarketCondition, TeamRoundStatus
from apps.classroom.serializers import ClassSerializer, TeamSerializer


class SimulationConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = SimulationConfig
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'created_by']


class SimulationSerializer(serializers.ModelSerializer):
    class_obj_info = ClassSerializer(source='class_obj', read_only=True)
    config_info = SimulationConfigSerializer(source='config', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    can_submit_decision = serializers.BooleanField(read_only=True)

    class Meta:
        model = Simulation
        fields = ['id', 'name', 'class_obj', 'class_obj_info', 'config', 'config_info',
                  'current_round', 'status', 'status_display', 'start_time', 'end_time',
                  'decision_deadline', 'created_at', 'is_active', 'can_submit_decision']
        read_only_fields = ['id', 'created_at', 'current_round', 'status', 'start_time', 'end_time']


class MarketConditionSerializer(serializers.ModelSerializer):
    class Meta:
        model = MarketCondition
        fields = '__all__'


class RoundSerializer(serializers.ModelSerializer):
    market_condition = MarketConditionSerializer(read_only=True)
    simulation_info = SimulationSerializer(source='simulation', read_only=True)

    class Meta:
        model = Round
        fields = ['id', 'simulation', 'simulation_info', 'round_number', 'market_demand',
                  'is_processed', 'processed_at', 'created_at', 'market_condition']
        read_only_fields = ['id', 'created_at', 'processed_at']


class TeamRoundStatusSerializer(serializers.ModelSerializer):
    team_info = TeamSerializer(source='team', read_only=True)
    round_info = RoundSerializer(source='round', read_only=True)

    class Meta:
        model = TeamRoundStatus
        fields = ['id', 'team', 'team_info', 'round', 'round_info',
                  'has_submitted', 'submitted_at', 'is_calculated']
        read_only_fields = ['id', 'submitted_at']
