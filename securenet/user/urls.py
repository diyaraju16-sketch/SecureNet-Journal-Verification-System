from django.urls import path,include
from . import views

app_name='user'

urlpatterns=[
    path ('',views.home,name = 'home'),
    path('privacy-policy/', views.privacy_policy_view, name='privacy_policy'),
    path('terms-conditions/', views.terms_conditions_view, name='terms_conditions'),
    path('journal-templates/', views.journal_templates_view, name='journal_templates'),
    path('journal-templates/verify/', views.verify_journal_pdf_view, name='verify_journal_pdf'),
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('tech/', views.tech_view, name='tech'),
    path('medical/', views.medical_view, name='medical'),
    path('management/', views.management_view, name='management'),
    path('arts/', views.arts_view, name='arts'),
    path('engineering/', views.engineering_view, name='engineering'),
    path('other/', views.other_view, name='other'),
    path('profile/', views.profile_view, name='profile'),
    path('submit/', views.submission_view, name='submission'),
    path('submissions/', views.submission_list_view, name='submission_list'),
    path('submissions/<int:pk>/', views.submission_detail_view, name='submission_detail'),
    path('predictions/', views.prediction_history_view, name='prediction_history'),
    path('predictions/<int:pk>/', views.prediction_detail_view, name='prediction_detail'),
    path('blacklist-search/', views.blacklist_search_view, name='blacklist_search'),
    path('fake-journal/tech/', views.tech_fake_journal_view, name='tech_fake_journal'),
    path('journal-history/', views.journal_prediction_history_view, name='journal_history'),
]
