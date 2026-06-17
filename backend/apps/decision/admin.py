from django.contrib import admin
from .models import Decision, OperationResult


@admin.register(Decision)
class DecisionAdmin(admin.ModelAdmin):
    list_display = ('team', 'round', 'price', 'advertising', 'service_investment', 'total_investment', 'submitted_at', 'is_final')
    list_filter = ('is_final', 'submitted_at', 'round')
    search_fields = ('team__name', 'remarks')
    ordering = ('-submitted_at',)

    def total_investment(self, obj):
        return obj.total_investment
    total_investment.short_description = '总投入(万元)'


@admin.register(OperationResult)
class OperationResultAdmin(admin.ModelAdmin):
    list_display = ('team', 'round', 'total_revenue', 'total_cost', 'net_profit', 'market_share', 'customer_satisfaction', 'occupancy_rate')
    list_filter = ('round', 'calculated_at')
    search_fields = ('team__name',)
    ordering = ('round', '-net_profit')
