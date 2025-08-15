from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    # Cabinet management
    path('cabinets/', views.CabinetListView.as_view(), name='cabinet_list'),
    path('cabinets/<uuid:pk>/', views.CabinetDetailView.as_view(), name='cabinet_detail'),
    path('cabinets/<uuid:pk>/settings/', views.CabinetSettingsView.as_view(), name='cabinet_settings'),
    
    # System information
    path('system/info/', views.system_info, name='system_info'),
    path('system/stats/', views.system_stats, name='system_stats'),
]
