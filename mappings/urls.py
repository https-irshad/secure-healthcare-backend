from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MappingViewSet

router = DefaultRouter()
router.register(r'mappings', MappingViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('mappings/<int:pk>/doctors/', MappingViewSet.as_view({'get': 'doctors_for_patient'}), name='patient-doctors'),
]
