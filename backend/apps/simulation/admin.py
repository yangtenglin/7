from django.contrib import admin
from .models import SimulationConfig, Simulation, Round, MarketCondition, TeamRoundStatus


@admin.register(SimulationConfig)
class SimulationConfigAdmin(admin.ModelAdmin):
    list_display = ('name', 'total_rounds', 'initial_cash', 'hotel_rooms', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'description')
    ordering = ('-created_at',)


@admin.register(Simulation)
class SimulationAdmin(admin.ModelAdmin):
    list_display = ('name', 'class_obj', 'config', 'current_round', 'status', 'start_time', 'end_time')
    list_filter = ('status', 'start_time', 'config')
    search_fields = ('name', 'class_obj__name')
    ordering = ('-created_at',)


@admin.register(Round)
class RoundAdmin(admin.ModelAdmin):
    list_display = ('simulation', 'round_number', 'market_demand', 'is_processed', 'processed_at')
    list_filter = ('is_processed', 'processed_at', 'simulation')
    search_fields = ('simulation__name',)
    ordering = ('simulation', 'round_number')


@admin.register(MarketCondition)
class MarketConditionAdmin(admin.ModelAdmin):
    list_display = ('round', 'actual_demand', 'economic_factor', 'season_factor', 'event_factor', 'event_description')
    list_filter = ('event_description',)
    search_fields = ('event_description',)
    ordering = ('-round__round_number',)


@admin.register(TeamRoundStatus)
class TeamRoundStatusAdmin(admin.ModelAdmin):
    list_display = ('team', 'round', 'has_submitted', 'submitted_at', 'is_calculated')
    list_filter = ('has_submitted', 'is_calculated', 'submitted_at')
    search_fields = ('team__name',)
    ordering = ('round', 'team')
