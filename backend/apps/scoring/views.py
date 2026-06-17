from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Score, FinalScore, RankingHistory
from .serializers import ScoreSerializer, FinalScoreSerializer, RankingHistorySerializer
from apps.simulation.models import Simulation


class IsTeacherOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (request.user.is_teacher or request.user.is_staff)


class ScoreViewSet(viewsets.ModelViewSet):
    queryset = Score.objects.all()
    serializer_class = ScoreSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['get', 'head', 'put', 'patch', 'post']

    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'add_comment']:
            return [IsTeacherOrAdmin()]
        return super().get_permissions()

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        simulation_id = self.request.query_params.get('simulation_id')
        round_id = self.request.query_params.get('round_id')
        team_id = self.request.query_params.get('team_id')

        if simulation_id:
            qs = qs.filter(round__simulation_id=simulation_id)
        if round_id:
            qs = qs.filter(round_id=round_id)
        if team_id:
            qs = qs.filter(team_id=team_id)

        if user.is_student:
            qs = qs.filter(team__members__student=user).distinct()
        elif user.is_teacher and not user.is_staff:
            qs = qs.filter(team__class_obj__teacher=user)

        return qs.order_by('round__round_number', 'rank')

    @action(detail=True, methods=['post'])
    def add_comment(self, request, pk=None):
        score = self.get_object()
        comment = request.data.get('comment', '')
        score.teacher_comment = comment
        score.save()
        return Response({'message': '评语已保存'})

    @action(detail=False, methods=['get'])
    def team_scores(self, request):
        team_id = request.query_params.get('team_id')
        if not team_id:
            return Response({'error': '需要team_id参数'}, status=status.HTTP_400_BAD_REQUEST)

        scores = self.get_queryset().filter(
            team_id=team_id
        ).select_related('round', 'result').order_by('round__round_number')
        serializer = self.get_serializer(scores, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def round_scores(self, request):
        round_id = request.query_params.get('round_id')
        if not round_id:
            return Response({'error': '需要round_id参数'}, status=status.HTTP_400_BAD_REQUEST)

        scores = self.get_queryset().filter(
            round_id=round_id
        ).select_related('team', 'result').order_by('rank')
        serializer = self.get_serializer(scores, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def ranking(self, request):
        simulation_id = request.query_params.get('simulation_id')
        round_number = request.query_params.get('round_number')

        if not simulation_id:
            return Response({'error': '需要simulation_id参数'}, status=status.HTTP_400_BAD_REQUEST)

        if round_number:
            scores = self.get_queryset().filter(
                round__simulation_id=simulation_id,
                round__round_number=round_number
            ).select_related('team').order_by('rank')
        else:
            simulation = Simulation.objects.get(id=simulation_id)
            scores = self.get_queryset().filter(
                round__simulation_id=simulation_id,
                round__round_number=simulation.current_round - 1
            ).select_related('team').order_by('rank')

        serializer = self.get_serializer(scores, many=True)
        return Response(serializer.data)


class FinalScoreViewSet(viewsets.ModelViewSet):
    queryset = FinalScore.objects.all()
    serializer_class = FinalScoreSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['get', 'head', 'put', 'patch', 'post']

    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'add_evaluation']:
            return [IsTeacherOrAdmin()]
        return super().get_permissions()

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        simulation_id = self.request.query_params.get('simulation_id')
        team_id = self.request.query_params.get('team_id')

        if simulation_id:
            qs = qs.filter(simulation_id=simulation_id)
        if team_id:
            qs = qs.filter(team_id=team_id)

        if user.is_student:
            qs = qs.filter(team__members__student=user).distinct()
        elif user.is_teacher and not user.is_staff:
            qs = qs.filter(simulation__class_obj__teacher=user)

        return qs.order_by('final_rank')

    @action(detail=True, methods=['post'])
    def add_evaluation(self, request, pk=None):
        final_score = self.get_object()
        evaluation = request.data.get('evaluation', '')
        grade = request.data.get('grade')
        final_score.teacher_evaluation = evaluation
        if grade:
            final_score.grade = grade
        final_score.save()
        return Response({'message': '评价已保存'})

    @action(detail=False, methods=['get'])
    def final_ranking(self, request):
        simulation_id = request.query_params.get('simulation_id')
        if not simulation_id:
            return Response({'error': '需要simulation_id参数'}, status=status.HTTP_400_BAD_REQUEST)

        final_scores = self.get_queryset().filter(
            simulation_id=simulation_id
        ).select_related('team').order_by('final_rank')
        serializer = self.get_serializer(final_scores, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def export_scores(self, request):
        simulation_id = request.query_params.get('simulation_id')
        if not simulation_id:
            return Response({'error': '需要simulation_id参数'}, status=status.HTTP_400_BAD_REQUEST)

        final_scores = self.get_queryset().filter(
            simulation_id=simulation_id
        ).select_related('team').order_by('final_rank')

        export_data = []
        for fs in final_scores:
            export_data.append({
                'rank': fs.final_rank,
                'team_name': fs.team.name,
                'members': [m.student.get_full_name() for m in fs.team.members.all()],
                'total_score': fs.total_score,
                'total_profit': float(fs.total_profit),
                'final_market_share': fs.final_market_share,
                'final_customer_satisfaction': fs.final_customer_satisfaction,
                'grade': fs.grade,
                'teacher_evaluation': fs.teacher_evaluation
            })

        return Response(export_data)


class RankingHistoryViewSet(viewsets.ModelViewSet):
    queryset = RankingHistory.objects.all()
    serializer_class = RankingHistorySerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['get', 'head']

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        simulation_id = self.request.query_params.get('simulation_id')

        if simulation_id:
            qs = qs.filter(simulation_id=simulation_id)

        if user.is_student:
            qs = qs.filter(simulation__class_obj__enrollments__student=user).distinct()
        elif user.is_teacher and not user.is_staff:
            qs = qs.filter(simulation__class_obj__teacher=user)

        return qs.order_by('round_number')

    @action(detail=False, methods=['get'])
    def trend(self, request):
        simulation_id = request.query_params.get('simulation_id')
        if not simulation_id:
            return Response({'error': '需要simulation_id参数'}, status=status.HTTP_400_BAD_REQUEST)

        histories = self.get_queryset().filter(
            simulation_id=simulation_id
        ).order_by('round_number')

        trend_data = {}
        for history in histories:
            for item in history.rankings:
                team_id = item['team_id']
                team_name = item['team_name']
                if team_id not in trend_data:
                    trend_data[team_id] = {
                        'team_id': team_id,
                        'team_name': team_name,
                        'ranks': []
                    }
                trend_data[team_id]['ranks'].append({
                    'round': history.round_number,
                    'rank': item['rank'],
                    'score': item['score']
                })

        return Response(list(trend_data.values()))
