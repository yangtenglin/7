import math
import random
from decimal import Decimal, ROUND_HALF_UP
from django.db import transaction
from django.utils import timezone
from apps.simulation.models import (
    Simulation, Round, MarketCondition, TeamRoundStatus, SimulationConfig
)
from apps.decision.models import Decision, OperationResult
from apps.scoring.models import Score, RankingHistory, FinalScore
from apps.classroom.models import Team


class HotelSimulationEngine:
    def __init__(self, simulation_id):
        self.simulation = Simulation.objects.select_related('config', 'class_obj').get(id=simulation_id)
        self.config = self.simulation.config
        self.teams = Team.objects.filter(class_obj=self.simulation.class_obj).prefetch_related('members')

    def calculate_market_demand(self, round_number):
        base_demand = self.config.base_demand
        growth_rate = self.config.demand_growth_rate
        growth_factor = (1 + growth_rate) ** (round_number - 1)
        return int(base_demand * growth_factor)

    def generate_market_condition(self, round_obj):
        economic_factor = random.uniform(0.85, 1.15)
        season_factor = 1.0 + 0.2 * math.sin(2 * math.pi * (round_obj.round_number / 12))

        event_chance = random.random()
        event_factor = 1.0
        event_description = None

        if event_chance < 0.1:
            event_factor = random.uniform(0.5, 0.8)
            event_description = '突发公共事件，旅游市场低迷'
        elif event_chance < 0.2:
            event_factor = random.uniform(1.2, 1.5)
            event_description = '举办大型活动，旅游需求激增'

        base_demand = self.calculate_market_demand(round_obj.round_number)
        actual_demand = int(base_demand * economic_factor * season_factor * event_factor)

        market_condition, created = MarketCondition.objects.update_or_create(
            round=round_obj,
            defaults={
                'economic_factor': round(economic_factor, 4),
                'season_factor': round(season_factor, 4),
                'event_factor': round(event_factor, 4),
                'event_description': event_description,
                'actual_demand': actual_demand
            }
        )
        round_obj.market_demand = actual_demand
        round_obj.save()
        return market_condition

    def calculate_team_demand_share(self, team_decision, all_decisions, market_condition):
        config = self.config
        total_demand = market_condition.actual_demand
        team_count = len(all_decisions)

        price_scores = []
        advertising_scores = []
        service_scores = []

        for decision in all_decisions:
            avg_price = float(sum(d.price for d in all_decisions)) / team_count
            price_score = (avg_price / float(decision.price)) ** abs(config.price_elasticity)
            price_scores.append(price_score)

            advertising_scores.append(float(decision.advertising) ** config.advertising_elasticity)
            total_service = float(decision.service_investment) + float(decision.staff_training) + float(decision.facility_upgrade)
            service_scores.append(total_service ** config.service_elasticity)

        total_price = sum(price_scores)
        total_advertising = sum(advertising_scores)
        total_service = sum(service_scores)

        idx = all_decisions.index(team_decision)

        if total_price > 0:
            price_share = price_scores[idx] / total_price
        else:
            price_share = 1 / team_count

        if total_advertising > 0:
            advertising_share = advertising_scores[idx] / total_advertising
        else:
            advertising_share = 1 / team_count

        if total_service > 0:
            service_share = service_scores[idx] / total_service
        else:
            service_share = 1 / team_count

        overall_share = (price_share * 0.5 + advertising_share * 0.3 + service_share * 0.2)
        team_demand = int(total_demand * overall_share)

        return team_demand, overall_share

    def calculate_operation_result(self, team, round_obj, decision, market_condition, all_decisions):
        team_demand, market_share = self.calculate_team_demand_share(decision, all_decisions, market_condition)

        hotel_rooms = self.config.hotel_rooms
        rooms_sold = min(team_demand, hotel_rooms)
        occupancy_rate = (rooms_sold / hotel_rooms) * 100 if hotel_rooms > 0 else 0

        price = float(decision.price)
        room_revenue = Decimal(str(rooms_sold * price / 10000)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        other_revenue = room_revenue * Decimal('0.15')

        total_revenue = room_revenue + other_revenue

        fixed_cost = self.config.fixed_cost
        variable_cost = Decimal(str(rooms_sold * float(self.config.variable_cost_per_room) / 10000)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        advertising_cost = decision.advertising
        service_cost = decision.service_investment
        training_cost = decision.staff_training
        facility_cost = decision.facility_upgrade

        total_cost = fixed_cost + variable_cost + advertising_cost + service_cost + training_cost + facility_cost

        operating_profit = total_revenue - total_cost
        tax_rate = Decimal('0.25')
        tax = max(operating_profit * tax_rate, Decimal('0'))
        net_profit = operating_profit - tax

        previous_result = OperationResult.objects.filter(
            team=team,
            round__round_number=round_obj.round_number - 1,
            round__simulation=self.simulation
        ).first()

        if previous_result:
            cumulative_profit = previous_result.cumulative_profit + net_profit
            cash_balance = previous_result.cash_balance + net_profit
            prev_satisfaction = previous_result.customer_satisfaction
            prev_service = previous_result.service_quality
            prev_brand = previous_result.brand_awareness
        else:
            cumulative_profit = net_profit
            cash_balance = self.config.initial_cash + net_profit
            prev_satisfaction = 70
            prev_service = 70
            prev_brand = 50

        service_investment_total = float(decision.service_investment + decision.staff_training)
        service_quality = min(prev_service + service_investment_total * 0.5 - occupancy_rate * 0.02, 100)
        service_quality = max(service_quality, 30)

        price_satisfaction = 100 - min((float(decision.price) - 300) * 0.05, 50)
        occupancy_satisfaction = 100 - max((occupancy_rate - 80) * 1.5, 0)
        customer_satisfaction = (price_satisfaction * 0.3 + service_quality * 0.5 + occupancy_satisfaction * 0.2)
        customer_satisfaction = min(max(customer_satisfaction * 0.3 + prev_satisfaction * 0.7, 20), 100)

        brand_awareness = min(prev_brand + float(decision.advertising) * 0.3, 100)
        brand_awareness = max(brand_awareness * 0.95, 20)

        result, created = OperationResult.objects.update_or_create(
            team=team,
            round=round_obj,
            defaults={
                'decision': decision,
                'occupancy_rate': round(occupancy_rate, 2),
                'rooms_sold': rooms_sold,
                'room_revenue': room_revenue,
                'other_revenue': other_revenue.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
                'total_revenue': total_revenue.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
                'fixed_cost': fixed_cost,
                'variable_cost': variable_cost,
                'advertising_cost': advertising_cost,
                'service_cost': service_cost,
                'training_cost': training_cost,
                'facility_cost': facility_cost,
                'total_cost': total_cost.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
                'operating_profit': operating_profit.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
                'net_profit': net_profit.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
                'market_share': round(market_share * 100, 2),
                'customer_satisfaction': round(customer_satisfaction, 2),
                'service_quality': round(service_quality, 2),
                'brand_awareness': round(brand_awareness, 2),
                'cumulative_profit': cumulative_profit.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
                'cash_balance': cash_balance.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            }
        )

        return result

    def calculate_scores(self, round_obj, results):
        config = self.config
        team_count = len(results)

        profits = [float(r.net_profit) for r in results]
        market_shares = [r.market_share for r in results]
        satisfactions = [r.customer_satisfaction for r in results]

        max_profit = max(profits) if profits else 1
        min_profit = min(profits) if profits else 0
        max_market = max(market_shares) if market_shares else 1
        max_satisfaction = max(satisfactions) if satisfactions else 1

        profit_range = max_profit - min_profit if max_profit != min_profit else 1

        scores = []
        for result in results:
            profit_norm = (float(result.net_profit) - min_profit) / profit_range * 100
            market_norm = (result.market_share / max_market) * 100 if max_market > 0 else 0
            satisfaction_norm = (result.customer_satisfaction / max_satisfaction) * 100 if max_satisfaction > 0 else 0

            previous_score = Score.objects.filter(
                team=result.team,
                round__round_number=round_obj.round_number - 1,
                round__simulation=self.simulation
            ).first()

            if previous_score:
                prev_total = previous_score.total_score
                current_total = (profit_norm * config.profit_weight +
                               market_norm * config.market_share_weight +
                               satisfaction_norm * config.customer_satisfaction_weight)
                growth = max((current_total - prev_total) / max(prev_total, 1) * 100, 0)
            else:
                growth = 0

            total_score = (profit_norm * config.profit_weight +
                          market_norm * config.market_share_weight +
                          satisfaction_norm * config.customer_satisfaction_weight) * 0.9 + growth * 0.1

            scores.append({
                'result': result,
                'profit_score': round(profit_norm, 2),
                'market_score': round(market_norm, 2),
                'satisfaction_score': round(satisfaction_norm, 2),
                'growth_score': round(growth, 2),
                'total_score': round(total_score, 2)
            })

        scores.sort(key=lambda x: x['total_score'], reverse=True)

        ranking_data = []
        for idx, score_data in enumerate(scores):
            rank = idx + 1
            previous_rank = None
            rank_change = 0

            if previous_score:
                previous_rank = previous_score.rank
                rank_change = previous_rank - rank

            Score.objects.update_or_create(
                team=score_data['result'].team,
                round=round_obj,
                defaults={
                    'result': score_data['result'],
                    'profit_score': score_data['profit_score'],
                    'market_share_score': score_data['market_score'],
                    'customer_satisfaction_score': score_data['satisfaction_score'],
                    'growth_score': score_data['growth_score'],
                    'total_score': score_data['total_score'],
                    'rank': rank,
                    'previous_rank': previous_rank,
                    'rank_change': rank_change
                }
            )

            ranking_data.append({
                'rank': rank,
                'team_id': score_data['result'].team.id,
                'team_name': score_data['result'].team.name,
                'score': score_data['total_score'],
                'rank_change': rank_change
            })

        RankingHistory.objects.update_or_create(
            simulation=self.simulation,
            round_number=round_obj.round_number,
            defaults={'rankings': ranking_data}
        )

        return scores

    def calculate_final_scores(self):
        teams = self.teams
        all_scores = Score.objects.filter(
            round__simulation=self.simulation
        ).select_related('team', 'result')

        final_scores = []
        for team in teams:
            team_scores = all_scores.filter(team=team)
            if not team_scores.exists():
                continue

            scores_list = list(team_scores)
            avg_profit = sum(s.profit_score for s in scores_list) / len(scores_list)
            avg_market = sum(s.market_share_score for s in scores_list) / len(scores_list)
            avg_satisfaction = sum(s.customer_satisfaction_score for s in scores_list) / len(scores_list)

            weights = [i+1 for i in range(len(scores_list))]
            total_weight = sum(weights)
            weighted_total = sum(s.total_score * w for s, w in zip(scores_list, weights)) / total_weight

            latest_result = OperationResult.objects.filter(
                team=team,
                round__simulation=self.simulation
            ).order_by('-round__round_number').first()

            final_scores.append({
                'team': team,
                'avg_profit': round(avg_profit, 2),
                'avg_market': round(avg_market, 2),
                'avg_satisfaction': round(avg_satisfaction, 2),
                'total_score': round(weighted_total, 2),
                'total_profit': latest_result.cumulative_profit if latest_result else Decimal('0'),
                'final_market_share': latest_result.market_share if latest_result else 0,
                'final_customer_satisfaction': latest_result.customer_satisfaction if latest_result else 0,
            })

        final_scores.sort(key=lambda x: x['total_score'], reverse=True)

        for idx, fs in enumerate(final_scores):
            rank = idx + 1
            grade = 'A' if rank <= 2 else 'B' if rank <= 4 else 'C' if rank <= 6 else 'D'

            FinalScore.objects.update_or_create(
                team=fs['team'],
                simulation=self.simulation,
                defaults={
                    'avg_profit_score': fs['avg_profit'],
                    'avg_market_share_score': fs['avg_market'],
                    'avg_customer_satisfaction_score': fs['avg_satisfaction'],
                    'total_score': fs['total_score'],
                    'final_rank': rank,
                    'total_profit': fs['total_profit'],
                    'final_market_share': fs['final_market_share'],
                    'final_customer_satisfaction': fs['final_customer_satisfaction'],
                    'grade': grade
                }
            )

        return final_scores

    @transaction.atomic
    def process_round(self, round_number=None):
        if round_number is None:
            round_number = self.simulation.current_round

        if round_number == 0:
            return {'error': '模拟尚未开始'}

        round_obj, created = Round.objects.get_or_create(
            simulation=self.simulation,
            round_number=round_number
        )

        if round_obj.is_processed:
            return {'error': '该回合已结算'}

        market_condition = self.generate_market_condition(round_obj)

        teams = self.teams
        decisions = []
        for team in teams:
            decision = Decision.objects.filter(team=team, round=round_obj).first()
            if decision is None:
                avg_price = (float(self.config.min_price) + float(self.config.max_price)) / 2
                decision = Decision.objects.create(
                    team=team,
                    round=round_obj,
                    price=Decimal(str(avg_price)),
                    advertising=Decimal('20'),
                    service_investment=Decimal('10'),
                    staff_training=Decimal('5'),
                    facility_upgrade=Decimal('5'),
                    remarks='系统默认决策'
                )
            decisions.append(decision)

            TeamRoundStatus.objects.update_or_create(
                team=team,
                round=round_obj,
                defaults={
                    'has_submitted': True,
                    'submitted_at': decision.submitted_at,
                    'is_calculated': True
                }
            )

        results = []
        for team, decision in zip(teams, decisions):
            result = self.calculate_operation_result(team, round_obj, decision, market_condition, decisions)
            results.append(result)

        self.calculate_scores(round_obj, results)

        round_obj.is_processed = True
        round_obj.processed_at = timezone.now()
        round_obj.save()

        return {
            'success': True,
            'round': round_number,
            'market_condition': {
                'actual_demand': market_condition.actual_demand,
                'economic_factor': market_condition.economic_factor,
                'event_description': market_condition.event_description
            },
            'results_count': len(results)
        }

    @transaction.atomic
    def process_all_rounds(self):
        results = []
        for r in range(1, self.config.total_rounds + 1):
            self.simulation.current_round = r
            self.simulation.save()
            result = self.process_round(r)
            results.append(result)

        self.simulation.status = 'completed'
        self.simulation.end_time = timezone.now()
        self.simulation.save()

        self.calculate_final_scores()

        return results

    def initialize_team_statuses(self):
        teams = self.teams
        for round_num in range(1, self.config.total_rounds + 1):
            round_obj, _ = Round.objects.get_or_create(
                simulation=self.simulation,
                round_number=round_num
            )
            for team in teams:
                TeamRoundStatus.objects.get_or_create(
                    team=team,
                    round=round_obj,
                    defaults={'has_submitted': False, 'is_calculated': False}
                )
