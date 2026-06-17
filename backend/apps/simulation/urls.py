from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    SimulationConfigViewSet, SimulationViewSet, RoundViewSet, TeamRoundStatusViewSet
)

router = DefaultRouter()
router.register('configs', SimulationConfigViewSet)
router.register('simulations', SimulationViewSet)
router.register('rounds', RoundViewSet)
router.register('team-statuses', TeamRoundStatusViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
