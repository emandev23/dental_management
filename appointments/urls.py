from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'appointments'

# Create router and register ViewSets
router = DefaultRouter()
router.register(r'appointments', views.AppointmentViewSet, basename='appointment')
router.register(r'time-slots', views.TimeSlotViewSet, basename='timeslot')
router.register(r'reminders', views.AppointmentReminderViewSet, basename='reminder')
router.register(r'waiting-list', views.WaitingListViewSet, basename='waitinglist')

urlpatterns = [
    # Include router URLs
    path('', include(router.urls)),
]
