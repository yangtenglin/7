from django.contrib import admin
from .models import Score, FinalScore, RankingHistory


@admin.register(Score)
class ScoreAdmin(admin.ModelAdmin):
    list_display = ('team', 'round', 'total_score', 'rank', 'profit_score', 'market_share_score', 'customer_satisfaction_score', 'rank_change')
    list_filter = ('round', 'rank')
    search_fields = ('team__name',)
    ordering = ('round', 'rank')


@admin.register(FinalScore)
class FinalScoreAdmin(admin.ModelAdmin):
    list_display = ('team', 'simulation', 'total_score', 'final_rank', 'grade', 'total_profit')
    list_filter = ('grade', 'simulation')
    search_fields = ('team__name',)
    ordering = ('simulation', 'final_rank')


@admin.register(RankingHistory)
class RankingHistoryAdmin(admin.ModelAdmin):
    list_display = ('simulation', 'round_number', 'created_at')
    list_filter = ('simulation', 'round_number')
    ordering = ('simulation', 'round_number')
