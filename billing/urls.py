from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'billing'

# Create router and register ViewSets
router = DefaultRouter()
router.register(r'invoices', views.InvoiceViewSet, basename='invoice')
router.register(r'invoice-items', views.InvoiceItemViewSet, basename='invoiceitem')
router.register(r'payments', views.PaymentViewSet, basename='payment')
router.register(r'insurance-claims', views.InsuranceClaimViewSet, basename='insuranceclaim')
router.register(r'payment-methods', views.PaymentMethodViewSet, basename='paymentmethod')

urlpatterns = [
    # Include router URLs
    path('', include(router.urls)),
]
