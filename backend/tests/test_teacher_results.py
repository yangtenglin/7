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


class TeacherResultsTestCase(TestCase):
    def setUp(self):
        UserFactory.reset_counters()
        self.client = APIClient()
        self.teacher = UserFactory.create_teacher()
        self.other_teacher = UserFactory.create_teacher()
        self.classroom_data = ClassroomFactory.create_full_classroom(
            self.teacher, student_count=12, team_count=4
        )
        self.simulation_data = SimulationFactory.create_full_simulation(self.classroom_data)
        self.simulation = self.simulation_data['simulation']
        self.config = self.simulation_data['config']
        self.engine = self.simulation_data['engine']
        self.teams = self.classroom_data['teams']
        self.students = self.classroom_data['students']

        self._complete_simulation_with_data()

    def _login(self, user):
        response = self.client.post(reverse('token_obtain_pair'), {
            'username': user.username,
            'password': 'test123456'
        })
        token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        return token

    def _complete_simulation_with_data(self):
        strategies = DecisionFactory.get_default_strategies()
        total_rounds = self.config.total_rounds

        for round_num in range(1, total_rounds + 1):
            self.simulation.current_round = round_num
            self.simulation.save()

            round_obj, _ = Round.objects.get_or_create(
                simulation=self.simulation, round_number=round_num
            )

            for i, team in enumerate(self.teams):
                DecisionFactory.create_decision(
                    team=team,
                    round_obj=round_obj,
                    submitted_by=team.leader,
                    **strategies[i]
                )

            result = self.engine.process_round(round_num)

        self.simulation.status = 'completed'
        self.simulation.current_round = total_rounds
        self.simulation.end_time = self.simulation.start_time
        self.simulation.save()
        self.engine.calculate_final_scores()

    def test_01_teacher_view_all_simulation_results(self):
        self._login(self.teacher)

        total_expected = OperationResult.objects.filter(
            round__simulation=self.simulation
        ).count()
        self.assertEqual(total_expected, self.config.total_rounds * 4)

        all_results = []
        page = 1
        while True:
            response = self.client.get(
                f"{reverse('operationresult-list')}?simulation_id={self.simulation.id}&page={page}"
            )
            self.assertEqual(response.status_code, status.HTTP_200_OK)

            if 'results' in response.data:
                all_results.extend(response.data['results'])
                if not response.data.get('next'):
                    break
            else:
                all_results = response.data
                break
            page += 1

        self.assertEqual(len(all_results), total_expected)

        for result in all_results:
            self.assertIn('team', result)
            self.assertIn('round', result)
            self.assertIn('net_profit', result)
            self.assertIn('market_share', result)

    def test_02_teacher_view_round_results(self):
        self._login(self.teacher)

        round_obj = Round.objects.get(simulation=self.simulation, round_number=1)
        response = self.client.get(
            f"{reverse('operationresult-round-results')}?round_id={round_obj.id}"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 4)

        results = response.data
        profits = [float(r['net_profit']) for r in results]
        self.assertEqual(profits, sorted(profits, reverse=True))

        top_result = results[0]
        self.assertIn('team', top_result)
        self.assertIn('occupancy_rate', top_result)
        self.assertIn('customer_satisfaction', top_result)
        self.assertIn('cash_balance', top_result)

    def test_03_teacher_view_team_comparison(self):
        self._login(self.teacher)

        response = self.client.get(
            f"{reverse('operationresult-comparison')}?simulation_id={self.simulation.id}"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 4)

        team_comparison = response.data[0]
        self.assertIn('team_id', team_comparison)
        self.assertIn('team_name', team_comparison)
        self.assertIn('rounds', team_comparison)
        self.assertEqual(len(team_comparison['rounds']), self.config.total_rounds)

        for round_data in team_comparison['rounds']:
            self.assertIn('round_number', round_data)
            self.assertIn('net_profit', round_data)
            self.assertIn('market_share', round_data)
            self.assertIn('customer_satisfaction', round_data)
            self.assertIn('occupancy_rate', round_data)

    def test_04_teacher_view_round_scores(self):
        self._login(self.teacher)

        round_obj = Round.objects.get(simulation=self.simulation, round_number=3)
        response = self.client.get(
            f"{reverse('score-round-scores')}?round_id={round_obj.id}"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 4)

        scores = response.data
        ranks = [s['rank'] for s in scores]
        self.assertEqual(ranks, [1, 2, 3, 4])

        for score in scores:
            self.assertIn('profit_score', score)
            self.assertIn('market_share_score', score)
            self.assertIn('customer_satisfaction_score', score)
            self.assertIn('total_score', score)
            self.assertIn('team', score)

    def test_05_teacher_view_ranking(self):
        self._login(self.teacher)

        response = self.client.get(
            f"{reverse('score-ranking')}?simulation_id={self.simulation.id}&round_number=5"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 4)

        ranking = response.data
        self.assertEqual(ranking[0]['rank'], 1)
        self.assertGreater(ranking[0]['total_score'], ranking[1]['total_score'])

    def test_06_teacher_view_final_ranking(self):
        self._login(self.teacher)

        response = self.client.get(
            f"{reverse('finalscore-final-ranking')}?simulation_id={self.simulation.id}"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 4)

        final_ranking = response.data
        self.assertEqual(final_ranking[0]['final_rank'], 1)
        self.assertEqual(final_ranking[0]['grade'], 'A')

        for fs in final_ranking:
            self.assertIn('avg_profit_score', fs)
            self.assertIn('avg_market_share_score', fs)
            self.assertIn('total_score', fs)
            self.assertIn('total_profit', fs)
            self.assertIn('final_market_share', fs)
            self.assertIn('team', fs)

    def test_07_teacher_export_scores(self):
        self._login(self.teacher)

        response = self.client.get(
            f"{reverse('finalscore-export-scores')}?simulation_id={self.simulation.id}"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 4)

        export_data = response.data
        for item in export_data:
            self.assertIn('rank', item)
            self.assertIn('team_name', item)
            self.assertIn('members', item)
            self.assertIn('total_score', item)
            self.assertIn('total_profit', item)
            self.assertIn('grade', item)
            self.assertIsInstance(item['members'], list)
            self.assertEqual(len(item['members']), 3)

        top_team = export_data[0]
        self.assertEqual(top_team['rank'], 1)
        self.assertEqual(top_team['grade'], 'A')

    def test_08_teacher_add_comment_to_score(self):
        self._login(self.teacher)

        score = Score.objects.filter(
            round__simulation=self.simulation,
            round__round_number=3
        ).order_by('rank').first()

        comment = '该团队本回合表现出色，定价策略合理，利润增长明显。继续保持！'
        response = self.client.post(
            reverse('score-add-comment', kwargs={'pk': score.id}),
            {'comment': comment}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['message'], '评语已保存')

        score.refresh_from_db()
        self.assertEqual(score.teacher_comment, comment)

    def test_09_teacher_add_final_evaluation(self):
        self._login(self.teacher)

        final_score = FinalScore.objects.get(
            simulation=self.simulation,
            final_rank=1
        )

        evaluation = '该团队在整个模拟经营过程中表现卓越，战略规划清晰，执行到位。' \
                     '利润和市场份额均位居前列，客户满意度持续提升。' \
                     '团队协作良好，展现了出色的酒店管理能力。'

        response = self.client.post(
            reverse('finalscore-add-evaluation', kwargs={'pk': final_score.id}),
            {'evaluation': evaluation, 'grade': 'A+'}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['message'], '评价已保存')

        final_score.refresh_from_db()
        self.assertEqual(final_score.teacher_evaluation, evaluation)
        self.assertEqual(final_score.grade, 'A+')

    def test_10_teacher_view_team_statuses(self):
        self._login(self.teacher)

        response = self.client.get(
            f"{reverse('simulation-team-statuses', kwargs={'pk': self.simulation.id})}?round=3"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 4)

        for status_data in response.data:
            self.assertIn('team', status_data)
            self.assertIn('has_submitted', status_data)
            self.assertIn('is_calculated', status_data)
            self.assertTrue(status_data['has_submitted'])
            self.assertTrue(status_data['is_calculated'])

    def test_11_teacher_view_ranking_trend(self):
        self._login(self.teacher)

        response = self.client.get(
            f"{reverse('rankinghistory-trend')}?simulation_id={self.simulation.id}"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 4)

        trend_data = response.data[0]
        self.assertIn('team_id', trend_data)
        self.assertIn('team_name', trend_data)
        self.assertIn('ranks', trend_data)
        self.assertEqual(len(trend_data['ranks']), self.config.total_rounds)

        for rank_item in trend_data['ranks']:
            self.assertIn('round', rank_item)
            self.assertIn('rank', rank_item)
            self.assertIn('score', rank_item)

    def test_12_teacher_view_all_decisions(self):
        self._login(self.teacher)

        expected_count = Decision.objects.filter(
            round__simulation=self.simulation
        ).count()
        self.assertEqual(expected_count, self.config.total_rounds * 4)

        all_results = []
        page = 1
        while True:
            response = self.client.get(
                f"{reverse('decision-list')}?simulation_id={self.simulation.id}&page={page}"
            )
            self.assertEqual(response.status_code, status.HTTP_200_OK)

            if 'results' in response.data:
                all_results.extend(response.data['results'])
                if not response.data.get('next'):
                    break
            else:
                all_results = response.data
                break
            page += 1

        self.assertEqual(len(all_results), expected_count)

        decision = all_results[0]
        self.assertIn('team', decision)
        self.assertIn('round', decision)
        self.assertIn('price', decision)
        self.assertIn('advertising', decision)
        self.assertIn('total_investment', decision)

    def test_13_teacher_view_team_decisions(self):
        self._login(self.teacher)

        team = self.teams[0]
        response = self.client.get(
            f"{reverse('decision-team-decisions')}?team_id={team.id}"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), self.config.total_rounds)

        decisions = response.data
        for i, decision in enumerate(decisions):
            self.assertEqual(decision['round_info']['round_number'], i + 1)

    def test_14_teacher_view_team_scores(self):
        self._login(self.teacher)

        team = self.teams[0]
        response = self.client.get(
            f"{reverse('score-team-scores')}?team_id={team.id}"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), self.config.total_rounds)

        scores = response.data
        for score in scores:
            self.assertIn('round', score)
            self.assertIn('total_score', score)
            self.assertIn('rank', score)

    def test_15_non_class_teacher_cannot_view_results(self):
        self.assertFalse(self.other_teacher.is_staff)
        self.assertTrue(self.other_teacher.is_teacher)

        self._login(self.other_teacher)

        visible_results = OperationResult.objects.filter(
            round__simulation=self.simulation,
            team__class_obj__teacher=self.other_teacher
        ).count()
        self.assertEqual(visible_results, 0)

        all_results = []
        page = 1
        while True:
            response = self.client.get(
                f"{reverse('operationresult-list')}?simulation_id={self.simulation.id}&page={page}"
            )
            self.assertEqual(response.status_code, status.HTTP_200_OK)

            if isinstance(response.data, dict) and 'results' in response.data:
                all_results.extend(response.data['results'])
                if not response.data.get('next'):
                    break
            else:
                all_results = response.data
                break
            page += 1

        self.assertEqual(len(all_results), visible_results)

        visible_final_scores = FinalScore.objects.filter(
            simulation=self.simulation,
            team__class_obj__teacher=self.other_teacher
        ).count()
        self.assertEqual(visible_final_scores, 0)

        response = self.client.get(
            f"{reverse('finalscore-final-ranking')}?simulation_id={self.simulation.id}"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        results = response.data
        if isinstance(results, dict) and 'results' in results:
            results = results['results']
        self.assertEqual(len(results), visible_final_scores)

    def test_16_student_cannot_add_comment(self):
        student = self.students[0]
        self._login(student)

        score = Score.objects.filter(
            round__simulation=self.simulation
        ).first()

        response = self.client.post(
            reverse('score-add-comment', kwargs={'pk': score.id}),
            {'comment': '学生试图添加评语'}
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_17_teacher_view_simulation_rounds(self):
        self._login(self.teacher)

        response = self.client.get(
            reverse('simulation-rounds', kwargs={'pk': self.simulation.id})
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), self.config.total_rounds)

        for round_data in response.data:
            self.assertIn('round_number', round_data)
            self.assertIn('market_demand', round_data)
            self.assertIn('is_processed', round_data)
            self.assertTrue(round_data['is_processed'])

    def test_18_teacher_view_detailed_team_result(self):
        self._login(self.teacher)

        result = OperationResult.objects.filter(
            round__simulation=self.simulation,
            round__round_number=5
        ).order_by('-net_profit').first()

        response = self.client.get(
            reverse('operationresult-detail', kwargs={'pk': result.id})
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = response.data
        self.assertIn('room_revenue', data)
        self.assertIn('other_revenue', data)
        self.assertIn('fixed_cost', data)
        self.assertIn('variable_cost', data)
        self.assertIn('operating_profit', data)
        self.assertIn('net_profit', data)
        self.assertIn('service_quality', data)
        self.assertIn('brand_awareness', data)
        self.assertIn('cumulative_profit', data)
        self.assertIn('cash_balance', data)

    def test_19_teacher_view_market_condition(self):
        self._login(self.teacher)

        round_obj = Round.objects.get(
            simulation=self.simulation,
            round_number=3
        )

        self.assertIsNotNone(round_obj.market_condition)
        self.assertGreater(round_obj.market_condition.actual_demand, 0)
        self.assertIsNotNone(round_obj.market_condition.economic_factor)

    def test_20_teacher_manage_simulation_lifecycle(self):
        self._login(self.teacher)

        UserFactory.reset_counters()
        new_classroom = ClassroomFactory.create_full_classroom(
            self.teacher, student_count=9, team_count=3
        )
        new_simulation_data = SimulationFactory.create_full_simulation(new_classroom)
        new_simulation = new_simulation_data['simulation']

        self.assertEqual(new_simulation.status, 'in_progress')
        self.assertEqual(new_simulation.current_round, 1)

        response = self.client.post(
            reverse('simulation-pause', kwargs={'pk': new_simulation.id})
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        new_simulation.refresh_from_db()
        self.assertEqual(new_simulation.status, 'paused')

        response = self.client.post(
            reverse('simulation-resume', kwargs={'pk': new_simulation.id})
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        new_simulation.refresh_from_db()
        self.assertEqual(new_simulation.status, 'in_progress')

        response = self.client.post(
            reverse('simulation-set-deadline', kwargs={'pk': new_simulation.id}),
            {'hours': 24}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        new_simulation.refresh_from_db()
        self.assertIsNotNone(new_simulation.decision_deadline)

    def test_21_teacher_view_team_members_in_results(self):
        self._login(self.teacher)

        response = self.client.get(
            f"{reverse('finalscore-export-scores')}?simulation_id={self.simulation.id}"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        export_data = response.data[0]
        self.assertIn('members', export_data)
        self.assertEqual(len(export_data['members']), 3)

        for member in export_data['members']:
            self.assertIsInstance(member, str)
            self.assertIn('测试', member)

    def test_22_teacher_view_cumulative_profit_trend(self):
        self._login(self.teacher)

        team = self.teams[0]
        results = OperationResult.objects.filter(
            team=team,
            round__simulation=self.simulation
        ).order_by('round__round_number')

        cumulative_profits = [float(r.cumulative_profit) for r in results]
        self.assertEqual(len(cumulative_profits), self.config.total_rounds)

        response = self.client.get(
            f"{reverse('operationresult-my-results')}?team_id={team.id}"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        result_data = response.data
        self.assertIn('cumulative_profit', result_data[0])
