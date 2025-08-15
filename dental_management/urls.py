"""
URL configuration for dental_management project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.documentation import include_docs_urls
from core import views as core_views

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Health check endpoints (root level)
    path('health/', core_views.health_check, name='health_check'),
    path('health/db/', core_views.database_health_check, name='database_health_check'),
    
    # API endpoints
    path('api/', include('core.urls')),
    path('api/auth/', include('authentication.urls')),
    path('api/patients/', include('patients.urls')),
    path('api/appointments/', include('appointments.urls')),
    path('api/treatments/', include('treatments.urls')),
    path('api/billing/', include('billing.urls')),
    path('api/documents/', include('documents.urls')),
    path('api/docs/', include_docs_urls(title='Dental Management API')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Admin site customization
admin.site.site_header = "Dental Management System"
admin.site.site_title = "Dental Management Admin"
admin.site.index_title = "Welcome to Dental Management Administration"
