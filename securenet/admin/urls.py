from django.urls import path
from . import views

app_name = 'admin_portal'

urlpatterns = [
    path('login/', views.admin_login_view, name='login'),
    path('dashboard/', views.admin_dashboard_view, name='dashboard'),
    path('users/', views.admin_users_view, name='users'),
    path('users/approve/<int:user_id>/', views.admin_approve_user, name='approve_user'),
    path('users/deactivate/<int:user_id>/', views.admin_deactivate_user, name='deactivate_user'),
    path('users/delete/<int:user_id>/', views.admin_delete_user, name='delete_user'),
    path('monitoring/', views.admin_monitoring_view, name='monitoring'),
    path('monitoring/export/', views.admin_export_predictions_csv, name='export_predictions_csv'),
    path('blacklist/', views.admin_blacklist_view, name='blacklist'),
    path('blacklist/add/', views.admin_add_blacklist, name='add_blacklist'),
    path('blacklist/delete/<int:item_id>/', views.admin_delete_blacklist, name='delete_blacklist'),
    path('reports/', views.admin_reports_view, name='reports'),
    path('messages/', views.admin_messages_view, name='messages'),
    path('logout/', views.admin_logout_view, name='logout'),
]
