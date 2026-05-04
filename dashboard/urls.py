from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_home, name='home'),
    path('users/', views.dashboard_users, name='users'),
    path('properties/', views.dashboard_properties, name='properties'),
    path('api/charts/', views.dashboard_api_chart, name='api_charts'),

    path('users/promouvoir/<int:user_id>/', views.promouvoir_user, name='promouvoir_user'),
    path('users/supprimer/<int:user_id>/', views.supprimer_user, name='supprimer_user'),
]
