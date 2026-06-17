from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ScoreViewSet, FinalScoreViewSet, RankingHistoryViewSet

router = DefaultRouter()
router.register('scores', ScoreViewSet)
router.register('final-scores', FinalScoreViewSet)
router.register('ranking-histories', RankingHistoryViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
