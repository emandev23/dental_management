from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'documents'

# Create router and register ViewSets
router = DefaultRouter()
router.register(r'patient-documents', views.PatientDocumentViewSet, basename='patientdocument')
router.register(r'treatment-documents', views.TreatmentDocumentViewSet, basename='treatmentdocument')
router.register(r'document-types', views.DocumentTypeViewSet, basename='documenttype')
router.register(r'consents', views.DocumentConsentViewSet, basename='consent')
router.register(r'audit-logs', views.DocumentAuditLogViewSet, basename='auditlog')

urlpatterns = [
    # Include router URLs
    path('', include(router.urls)),
]
