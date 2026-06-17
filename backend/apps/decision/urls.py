from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DecisionViewSet, OperationResultViewSet

router = DefaultRouter()
router.register('decisions', DecisionViewSet)
router.register('results', OperationResultViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
