from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_home, name='home'),
    path('users/', views.dashboard_users, name='users'),
    path('properties/', views.dashboard_properties, name='properties'),
    path('api/charts/', views.dashboard_api_chart, name='api_charts'),
]
