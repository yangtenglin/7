from rest_framework import serializers
from .models import Decision, OperationResult
from apps.simulation.serializers import RoundSerializer
from apps.classroom.serializers import TeamSerializer


class DecisionSerializer(serializers.ModelSerializer):
    team_info = TeamSerializer(source='team', read_only=True)
    round_info = RoundSerializer(source='round', read_only=True)
    total_investment = serializers.DecimalField(max_digits=15, decimal_places=2, read_only=True)
    submitted_by_name = serializers.CharField(source='submitted_by.get_full_name', read_only=True)

    class Meta:
        model = Decision
        fields = ['id', 'team', 'team_info', 'round', 'round_info', 'price', 'advertising',
                  'service_investment', 'staff_training', 'facility_upgrade', 'remarks',
                  'submitted_by', 'submitted_by_name', 'submitted_at', 'is_final', 'total_investment']
        read_only_fields = ['id', 'submitted_by', 'submitted_at', 'is_final', 'total_investment']


class DecisionSubmitSerializer(serializers.Serializer):
    round_id = serializers.IntegerField()
    team_id = serializers.IntegerField()
    price = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=200, max_value=2000)
    advertising = serializers.DecimalField(max_digits=15, decimal_places=2, min_value=0, max_value=100)
    service_investment = serializers.DecimalField(max_digits=15, decimal_places=2, min_value=0, max_value=50)
    staff_training = serializers.DecimalField(max_digits=15, decimal_places=2, min_value=0, max_value=30, default=0)
    facility_upgrade = serializers.DecimalField(max_digits=15, decimal_places=2, min_value=0, max_value=50, default=0)
    remarks = serializers.CharField(allow_blank=True, required=False)


class OperationResultSerializer(serializers.ModelSerializer):
    team_info = TeamSerializer(source='team', read_only=True)
    round_info = RoundSerializer(source='round', read_only=True)
    decision_info = DecisionSerializer(source='decision', read_only=True)

    class Meta:
        model = OperationResult
        fields = ['id', 'team', 'team_info', 'round', 'round_info', 'decision', 'decision_info',
                  'occupancy_rate', 'rooms_sold', 'room_revenue', 'other_revenue', 'total_revenue',
                  'fixed_cost', 'variable_cost', 'advertising_cost', 'service_cost', 'training_cost',
                  'facility_cost', 'total_cost', 'operating_profit', 'net_profit', 'market_share',
                  'customer_satisfaction', 'service_quality', 'brand_awareness', 'cumulative_profit',
                  'cash_balance', 'calculated_at']
        read_only_fields = ['id', 'calculated_at']
