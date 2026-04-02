from django.urls import path, include
from django.contrib.auth import views as auth_views
from .views import (
    DashboardView, HomeView, SignUpView, SettingsView, 
    OwnerListView, OwnerCreateView, OwnerUpdateView, OwnerDeleteView,
    DogListView, DogCreateView, DogUpdateView, DogDeleteView,
    ServiceListView, ServiceCreateView, ServiceUpdateView, ServiceDeleteView,
    AppointmentListView, AppointmentCreateView, AppointmentUpdateView, AppointmentDeleteView,
    AppointmentStatusUpdateView,
    TeamListView, TeamMemberCreateView, TeamMemberUpdateView, TeamMemberDeleteView
)

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    path('settings/', SettingsView.as_view(), name='settings'),
    path('signup/', SignUpView.as_view(), name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='user/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    # Gestion de l'équipe
    path('equipe/', TeamListView.as_view(), name='team_list'),
    path('equipe/nouveau/', TeamMemberCreateView.as_view(), name='team_create'),
    path('equipe/<int:pk>/modifier/', TeamMemberUpdateView.as_view(), name='team_update'),
    path('equipe/<int:pk>/supprimer/', TeamMemberDeleteView.as_view(), name='team_delete'),
    
    # Gestion des clients
    path('clients/', OwnerListView.as_view(), name='owner_list'),
    path('clients/nouveau/', OwnerCreateView.as_view(), name='owner_create'),
    path('clients/<int:pk>/modifier/', OwnerUpdateView.as_view(), name='owner_update'),
    path('clients/<int:pk>/supprimer/', OwnerDeleteView.as_view(), name='owner_delete'),
    
    # Gestion des chiens
    path('chiens/', DogListView.as_view(), name='dog_list'),
    path('chiens/nouveau/', DogCreateView.as_view(), name='dog_create'),
    path('chiens/<int:pk>/modifier/', DogUpdateView.as_view(), name='dog_update'),
    path('chiens/<int:pk>/supprimer/', DogDeleteView.as_view(), name='dog_delete'),

    # Gestion des services
    path('services/', ServiceListView.as_view(), name='service_list'),
    path('services/nouveau/', ServiceCreateView.as_view(), name='service_create'),
    path('services/<int:pk>/modifier/', ServiceUpdateView.as_view(), name='service_update'),
    path('services/<int:pk>/supprimer/', ServiceDeleteView.as_view(), name='service_delete'),

    # Gestion du Planning
    path('planning/', AppointmentListView.as_view(), name='appointment_list'),
    path('planning/nouveau/', AppointmentCreateView.as_view(), name='appointment_create'),
    path('planning/<int:pk>/modifier/', AppointmentUpdateView.as_view(), name='appointment_update'),
    path('planning/<int:pk>/status/', AppointmentStatusUpdateView.as_view(), name='appointment_status_update'),
    path('planning/<int:pk>/supprimer/', AppointmentDeleteView.as_view(), name='appointment_delete'),
]
