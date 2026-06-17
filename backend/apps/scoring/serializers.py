from rest_framework import serializers
from .models import Score, FinalScore, RankingHistory
from apps.classroom.serializers import TeamSerializer
from apps.simulation.serializers import RoundSerializer, SimulationSerializer
from apps.decision.serializers import OperationResultSerializer


class ScoreSerializer(serializers.ModelSerializer):
    team_info = TeamSerializer(source='team', read_only=True)
    round_info = RoundSerializer(source='round', read_only=True)
    result_info = OperationResultSerializer(source='result', read_only=True)

    class Meta:
        model = Score
        fields = ['id', 'team', 'team_info', 'round', 'round_info', 'result', 'result_info',
                  'profit_score', 'market_share_score', 'customer_satisfaction_score', 'growth_score',
                  'total_score', 'rank', 'previous_rank', 'rank_change', 'teacher_comment', 'created_at']
        read_only_fields = ['id', 'created_at']


class FinalScoreSerializer(serializers.ModelSerializer):
    team_info = TeamSerializer(source='team', read_only=True)
    simulation_info = SimulationSerializer(source='simulation', read_only=True)

    class Meta:
        model = FinalScore
        fields = ['id', 'team', 'team_info', 'simulation', 'simulation_info',
                  'avg_profit_score', 'avg_market_share_score', 'avg_customer_satisfaction_score',
                  'total_score', 'final_rank', 'total_profit', 'final_market_share',
                  'final_customer_satisfaction', 'teacher_evaluation', 'grade', 'created_at']
        read_only_fields = ['id', 'created_at']


class RankingHistorySerializer(serializers.ModelSerializer):
    simulation_info = SimulationSerializer(source='simulation', read_only=True)

    class Meta:
        model = RankingHistory
        fields = ['id', 'simulation', 'simulation_info', 'round_number', 'rankings', 'created_at']
        read_only_fields = ['id', 'created_at']
