from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'treatments'

# Create router and register ViewSets
router = DefaultRouter()
router.register(r'treatment-plans', views.TreatmentPlanViewSet, basename='treatmentplan')
router.register(r'procedures', views.TreatmentProcedureViewSet, basename='procedure')
router.register(r'sessions', views.TreatmentSessionViewSet, basename='session')
router.register(r'prescriptions', views.PrescriptionViewSet, basename='prescription')
router.register(r'ccam-codes', views.CCAMCodeViewSet, basename='ccamcode')

urlpatterns = [
    # Include router URLs
    path('', include(router.urls)),
]
