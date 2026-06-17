from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from decimal import Decimal
from .factories import UserFactory, ClassroomFactory, SimulationFactory, DecisionFactory
from apps.simulation.models import Simulation, Round, TeamRoundStatus
from apps.decision.models import Decision, OperationResult
from apps.scoring.models import Score, FinalScore, RankingHistory

User = get_user_model()


class HotelSimulationE2ETestCase(TestCase):
    def setUp(self):
        UserFactory.reset_counters()
        self.client = APIClient()
        self.teacher = UserFactory.create_teacher()
        self.classroom_data = ClassroomFactory.create_full_classroom(
            self.teacher, student_count=12, team_count=4
        )
        self.simulation_data = SimulationFactory.create_full_simulation(self.classroom_data)
        self.simulation = self.simulation_data['simulation']
        self.config = self.simulation_data['config']
        self.engine = self.simulation_data['engine']
        self.teams = self.classroom_data['teams']
        self.students = self.classroom_data['students']

    def _login(self, user):
        response = self.client.post(reverse('token_obtain_pair'), {
            'username': user.username,
            'password': 'test123456'
        })
        token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        return token

    def test_01_student_grouping_and_enrollment(self):
        class_obj = self.classroom_data['class_obj']
        self.assertEqual(class_obj.student_count, 12)
        self.assertEqual(class_obj.team_count, 4)

        for team in self.teams:
            self.assertEqual(team.member_count, 3)
            self.assertIsNotNone(team.leader)

        team1_students = list(self.teams[0].members.values_list('student__username', flat=True))
        self.assertEqual(len(team1_students), 3)
        for username in team1_students:
            self.assertIn('student', username)

    def test_02_simulation_initialization(self):
        self.assertEqual(self.simulation.status, 'in_progress')
        self.assertEqual(self.simulation.current_round, 1)
        self.assertIsNotNone(self.simulation.start_time)

        round_obj = Round.objects.get(simulation=self.simulation, round_number=1)
        self.assertIsNotNone(round_obj)

        statuses = TeamRoundStatus.objects.filter(round__simulation=self.simulation)
        self.assertEqual(statuses.count(), 24)

        for team in self.teams:
            team_status = TeamRoundStatus.objects.get(team=team, round__round_number=1)
            self.assertFalse(team_status.has_submitted)
            self.assertFalse(team_status.is_calculated)

    def test_03_student_submit_decision_api(self):
        student = self.students[0]
        self._login(student)

        team = self.teams[0]
        round_obj = Round.objects.get(simulation=self.simulation, round_number=1)

        decision_data = {
            'team_id': team.id,
            'round_id': round_obj.id,
            'price': '428.00',
            'advertising': '25.00',
            'service_investment': '18.00',
            'staff_training': '8.00',
            'facility_upgrade': '5.00',
            'remarks': '第一回合决策，采取中高端定位策略'
        }

        response = self.client.post(reverse('decision-submit'), decision_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['message'], '决策提交成功')

        decision = Decision.objects.get(team=team, round=round_obj)
        self.assertEqual(decision.price, Decimal('428.00'))
        self.assertEqual(decision.advertising, Decimal('25.00'))
        self.assertEqual(decision.submitted_by, student)
        self.assertTrue(decision.is_final)

        team_status = TeamRoundStatus.objects.get(team=team, round=round_obj)
        self.assertTrue(team_status.has_submitted)
        self.assertIsNotNone(team_status.submitted_at)

    def test_04_non_team_member_cannot_submit_decision(self):
        other_student = self.students[3]
        self._login(other_student)

        team = self.teams[0]
        round_obj = Round.objects.get(simulation=self.simulation, round_number=1)

        decision_data = {
            'team_id': team.id,
            'round_id': round_obj.id,
            'price': '500.00',
            'advertising': '30.00',
            'service_investment': '20.00',
            'staff_training': '10.00',
            'facility_upgrade': '5.00'
        }

        response = self.client.post(reverse('decision-submit'), decision_data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_05_all_teams_submit_decisions(self):
        strategies = DecisionFactory.get_default_strategies()
        submitted_by_map = {}

        for i, team in enumerate(self.teams):
            team_leader = team.leader
            submitted_by_map[team.id] = team_leader
            self._login(team_leader)

            round_obj = Round.objects.get(simulation=self.simulation, round_number=1)

            strategy = strategies[i]
            decision_data = {
                'team_id': team.id,
                'round_id': round_obj.id,
                'price': str(strategy['price']),
                'advertising': str(strategy['advertising']),
                'service_investment': str(strategy['service_investment']),
                'staff_training': str(strategy['staff_training']),
                'facility_upgrade': str(strategy['facility_upgrade']),
                'remarks': strategy['remarks']
            }

            response = self.client.post(reverse('decision-submit'), decision_data)
            self.assertEqual(response.status_code, status.HTTP_200_OK)

        submitted_count = TeamRoundStatus.objects.filter(
            round__simulation=self.simulation,
            round__round_number=1,
            has_submitted=True
        ).count()
        self.assertEqual(submitted_count, 4)

        decisions = Decision.objects.filter(round__simulation=self.simulation, round__round_number=1)
        self.assertEqual(decisions.count(), 4)

    def test_06_process_round_and_generate_results(self):
        self.test_05_all_teams_submit_decisions()

        self._login(self.teacher)

        response = self.client.post(
            reverse('simulation-process-round', kwargs={'pk': self.simulation.id})
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertEqual(response.data['round'], 1)
        self.assertEqual(response.data['results_count'], 4)

        results = OperationResult.objects.filter(round__simulation=self.simulation, round__round_number=1)
        self.assertEqual(results.count(), 4)

        for result in results:
            self.assertGreater(result.occupancy_rate, 0)
            self.assertGreater(result.rooms_sold, 0)
            self.assertIsNotNone(result.net_profit)
            self.assertGreater(result.market_share, 0)
            self.assertGreater(result.customer_satisfaction, 0)

        total_market_share = sum(r.market_share for r in results)
        self.assertAlmostEqual(total_market_share, 100, places=0)

    def test_07_score_calculation_and_ranking(self):
        self.test_06_process_round_and_generate_results()

        scores = Score.objects.filter(round__simulation=self.simulation, round__round_number=1)
        self.assertEqual(scores.count(), 4)

        for score in scores:
            self.assertGreater(score.total_score, 0)
            self.assertGreater(score.rank, 0)
            self.assertLessEqual(score.rank, 4)

        ranks = [s.rank for s in scores]
        self.assertEqual(sorted(ranks), [1, 2, 3, 4])

        ranking_history = RankingHistory.objects.get(
            simulation=self.simulation, round_number=1
        )
        self.assertEqual(len(ranking_history.rankings), 4)
        self.assertEqual(ranking_history.rankings[0]['rank'], 1)

    def test_08_student_view_own_results(self):
        self.test_07_score_calculation_and_ranking()

        student = self.students[0]
        self._login(student)

        team = self.teams[0]
        response = self.client.get(f"{reverse('operationresult-my-results')}?team_id={team.id}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

        result_data = response.data[0]
        self.assertIn('net_profit', result_data)
        self.assertIn('market_share', result_data)
        self.assertIn('customer_satisfaction', result_data)
        self.assertIn('occupancy_rate', result_data)

        response = self.client.get(f"{reverse('score-team-scores')}?team_id={team.id}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_09_multiple_rounds_simulation(self):
        strategies = DecisionFactory.get_default_strategies()
        total_rounds = self.config.total_rounds

        for round_num in range(1, total_rounds + 1):
            self.simulation.current_round = round_num
            self.simulation.save()

            round_obj, _ = Round.objects.get_or_create(
                simulation=self.simulation, round_number=round_num
            )

            submitted_by_map = {}
            for i, team in enumerate(self.teams):
                submitted_by_map[team.id] = team.leader
                self._login(team.leader)

                decision_data = {
                    'team_id': team.id,
                    'round_id': round_obj.id,
                    'price': str(strategies[i]['price']),
                    'advertising': str(strategies[i]['advertising']),
                    'service_investment': str(strategies[i]['service_investment']),
                    'staff_training': str(strategies[i]['staff_training']),
                    'facility_upgrade': str(strategies[i]['facility_upgrade']),
                    'remarks': f'第{round_num}回合决策'
                }

                response = self.client.post(reverse('decision-submit'), decision_data)
                self.assertEqual(response.status_code, status.HTTP_200_OK)

            self._login(self.teacher)
            response = self.client.post(
                reverse('simulation-process-round', kwargs={'pk': self.simulation.id})
            )
            self.assertEqual(response.status_code, status.HTTP_200_OK)

        all_results = OperationResult.objects.filter(round__simulation=self.simulation)
        self.assertEqual(all_results.count(), total_rounds * 4)

        all_scores = Score.objects.filter(round__simulation=self.simulation)
        self.assertEqual(all_scores.count(), total_rounds * 4)

        team1_results = OperationResult.objects.filter(
            team=self.teams[0], round__simulation=self.simulation
        ).order_by('round__round_number')

        profits = [float(r.net_profit) for r in team1_results]
        self.assertEqual(len(profits), total_rounds)

        final_cash = team1_results.last().cash_balance
        self.assertIsNotNone(final_cash)

    def test_10_final_scores_and_ranking(self):
        self.test_09_multiple_rounds_simulation()

        self.simulation.refresh_from_db()
        self.engine.calculate_final_scores()

        final_scores = FinalScore.objects.filter(simulation=self.simulation)
        self.assertEqual(final_scores.count(), 4)

        for fs in final_scores:
            self.assertGreater(fs.total_score, 0)
            self.assertGreater(fs.final_rank, 0)
            self.assertLessEqual(fs.final_rank, 4)
            self.assertIn(fs.grade, ['A', 'B', 'C', 'D'])

        ranks = [fs.final_rank for fs in final_scores]
        self.assertEqual(sorted(ranks), [1, 2, 3, 4])

        top_team = FinalScore.objects.get(simulation=self.simulation, final_rank=1)
        self.assertEqual(top_team.grade, 'A')

        self._login(self.teacher)
        response = self.client.get(
            f"{reverse('finalscore-final-ranking')}?simulation_id={self.simulation.id}"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 4)
        self.assertEqual(response.data[0]['final_rank'], 1)

    def test_11_decision_deadline_enforcement(self):
        self._login(self.teacher)

        response = self.client.post(
            reverse('simulation-set-deadline', kwargs={'pk': self.simulation.id}),
            {'hours': 0}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.simulation.refresh_from_db()
        self.assertIsNotNone(self.simulation.decision_deadline)
        self.assertFalse(self.simulation.can_submit_decision)

        student = self.students[0]
        self._login(student)

        team = self.teams[0]
        round_obj = Round.objects.get(simulation=self.simulation, round_number=1)

        decision_data = {
            'team_id': team.id,
            'round_id': round_obj.id,
            'price': '500.00',
            'advertising': '30.00',
            'service_investment': '20.00',
            'staff_training': '10.00',
            'facility_upgrade': '5.00'
        }

        response = self.client.post(reverse('decision-submit'), decision_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('当前无法提交决策', response.data['error'])

    def test_12_student_view_ranking(self):
        self.test_07_score_calculation_and_ranking()

        student = self.students[0]
        self._login(student)

        response = self.client.get(
            f"{reverse('score-ranking')}?simulation_id={self.simulation.id}&round_number=1"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

        ranking_data = response.data
        self.assertIn('team', ranking_data[0])
        self.assertIn('total_score', ranking_data[0])
        self.assertEqual(ranking_data[0]['team'], self.teams[0].id)

    def test_13_comparison_data(self):
        self.test_07_score_calculation_and_ranking()

        student = self.students[0]
        self._login(student)

        response = self.client.get(
            f"{reverse('operationresult-comparison')}?simulation_id={self.simulation.id}"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 4)

        team_data = response.data[0]
        self.assertIn('team_id', team_data)
        self.assertIn('team_name', team_data)
        self.assertIn('rounds', team_data)
        self.assertEqual(len(team_data['rounds']), 1)

        round_data = team_data['rounds'][0]
        self.assertIn('net_profit', round_data)
        self.assertIn('market_share', round_data)
        self.assertIn('customer_satisfaction', round_data)

    def test_14_decision_modification_before_deadline(self):
        student = self.students[0]
        self._login(student)

        team = self.teams[0]
        round_obj = Round.objects.get(simulation=self.simulation, round_number=1)

        decision_data = {
            'team_id': team.id,
            'round_id': round_obj.id,
            'price': '400.00',
            'advertising': '20.00',
            'service_investment': '15.00',
            'staff_training': '5.00',
            'facility_upgrade': '3.00'
        }

        response = self.client.post(reverse('decision-submit'), decision_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['is_new'])

        decision_data['price'] = '450.00'
        decision_data['advertising'] = '30.00'

        response = self.client.post(reverse('decision-submit'), decision_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data['is_new'])

        decision = Decision.objects.get(team=team, round=round_obj)
        self.assertEqual(decision.price, Decimal('450.00'))
        self.assertEqual(decision.advertising, Decimal('30.00'))

    def test_15_default_decision_for_missing_submission(self):
        strategies = DecisionFactory.get_default_strategies()

        for i, team in enumerate(self.teams[1:]):
            team_leader = team.leader
            self._login(team_leader)

            round_obj = Round.objects.get(simulation=self.simulation, round_number=1)

            strategy = strategies[i]
            decision_data = {
                'team_id': team.id,
                'round_id': round_obj.id,
                'price': str(strategy['price']),
                'advertising': str(strategy['advertising']),
                'service_investment': str(strategy['service_investment']),
                'staff_training': str(strategy['staff_training']),
                'facility_upgrade': str(strategy['facility_upgrade']),
            }

            response = self.client.post(reverse('decision-submit'), decision_data)
            self.assertEqual(response.status_code, status.HTTP_200_OK)

        self._login(self.teacher)
        response = self.client.post(
            reverse('simulation-process-round', kwargs={'pk': self.simulation.id})
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        team1_result = OperationResult.objects.get(team=self.teams[0], round__round_number=1)
        self.assertIsNotNone(team1_result)
        self.assertIsNotNone(team1_result.decision)
        self.assertEqual(team1_result.decision.remarks, '系统默认决策')
