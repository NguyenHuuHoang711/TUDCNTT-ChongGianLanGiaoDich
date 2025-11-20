from django.urls import path
from . import views

app_name = 'performance_dashboard'

urlpatterns = [
    path('', views.predict_transaction_view, name='dashboard'),
    path('predict/', views.predict_transaction_view, name='predict'),
]
