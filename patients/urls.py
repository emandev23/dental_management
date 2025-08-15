from django.urls import path
from . import views

app_name = 'patients'

urlpatterns = [
    # Patient management
    path('', views.PatientListView.as_view(), name='patient_list'),
    path('<uuid:pk>/', views.PatientDetailView.as_view(), name='patient_detail'),
    path('search/', views.PatientSearchView.as_view(), name='patient_search'),
    
    # Medical history
    path('<uuid:pk>/medical-history/', views.PatientMedicalHistoryView.as_view(), name='patient_medical_history'),
    path('medical-history/<uuid:pk>/', views.MedicalHistoryDetailView.as_view(), name='medical_history_detail'),
    
    # Insurance management
    path('<uuid:pk>/insurance/', views.PatientInsuranceView.as_view(), name='patient_insurance'),
    path('insurance/<uuid:pk>/', views.InsuranceDetailView.as_view(), name='insurance_detail'),
    
    # Patient consent
    path('<uuid:pk>/consents/', views.PatientConsentView.as_view(), name='patient_consents'),
    path('consents/<uuid:pk>/', views.ConsentDetailView.as_view(), name='consent_detail'),
    
    # Patient statistics
    path('stats/', views.PatientStatsView.as_view(), name='patient_stats'),
    path('stats/<uuid:pk>/', views.PatientIndividualStatsView.as_view(), name='patient_individual_stats'),
]
