from django.shortcuts import render, redirect
from django.contrib import messages
from django.db import models
from django.views.generic import TemplateView, CreateView, UpdateView, DeleteView
from django.utils import timezone
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django import forms
from django.urls import reverse_lazy
from .models import Appointment, Dog, Owner, Service, Organization, UserProfile

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

class AdminRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and hasattr(self.request.user, 'profile') and self.request.user.profile.role == 'admin'

# --- AUTHENTICATION & SAAS SIGNUP ---

class SignUpForm(forms.ModelForm):
    salon_name = forms.CharField(label="Nom de votre Salon", max_length=200)
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
            org = Organization.objects.create(name=self.cleaned_data['salon_name'])
            UserProfile.objects.create(user=user, organization=org, role='admin')
        return user

class SignUpView(CreateView):
    form_class = SignUpForm
    template_name = 'user/signup.html'
    success_url = reverse_lazy('dashboard')

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        return redirect(self.success_url)

from django.contrib.auth.views import LoginView as AuthLoginView

class LoginView(AuthLoginView):
    """
    Display the login form and handle the login action.
    """
    template_name = "admin/pages/authentication/sign-in.html"
    redirect_authenticated_user = False

# --- GESTION DE L'EQUIPE ---

class TeamMemberCreateForm(forms.ModelForm):
    password = forms.CharField(label="Mot de passe", widget=forms.PasswordInput)
    role = forms.ChoiceField(label="Rôle", choices=UserProfile.ROLE_CHOICES, initial='employee')
    phone = forms.CharField(label="Téléphone", max_length=20, required=False)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password']

    def save(self, commit=True, organization=None):
        user = super().save(commit=False)
        if self.cleaned_data["password"]:
            user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
            if organization:
                UserProfile.objects.create(
                    user=user,
                    organization=organization,
                    role=self.cleaned_data['role'],
                    phone=self.cleaned_data['phone']
                )
        return user

class TeamMemberUpdateForm(forms.ModelForm):
    role = forms.ChoiceField(label="Rôle", choices=UserProfile.ROLE_CHOICES)
    phone = forms.CharField(label="Téléphone", max_length=20, required=False)

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']

    def __init__(self, *args, **kwargs):
        self.profile = kwargs.pop('profile')
        super().__init__(*args, **kwargs)
        self.fields['role'].initial = self.profile.role
        self.fields['phone'].initial = self.profile.phone

    def save(self, commit=True):
        user = super().save(commit=commit)
        self.profile.role = self.cleaned_data['role']
        self.profile.phone = self.cleaned_data['phone']
        if commit:
            self.profile.save()
        return user

class TeamListView(AdminRequiredMixin, TemplateView):
    template_name = 'admin/team_list.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        org = self.request.user.profile.organization
        # On récupère les membres avec le nombre de rendez-vous terminés
        context['members'] = UserProfile.objects.filter(organization=org).select_related('user').annotate(
            completed_appointments=models.Count(
                'user__assigned_appointments',
                filter=models.Q(user__assigned_appointments__status='completed')
            )
        )
        return context

class TeamMemberCreateView(AdminRequiredMixin, CreateView):
    form_class = TeamMemberCreateForm
    template_name = 'admin/team_form.html'
    success_url = reverse_lazy('team_list')

    def form_valid(self, form):
        org = self.request.user.profile.organization
        form.save(organization=org)
        messages.success(self.request, "Membre de l'équipe ajouté avec succès.")
        return redirect(self.success_url)

class TeamMemberUpdateView(AdminRequiredMixin, UpdateView):
    model = User
    form_class = TeamMemberUpdateForm
    template_name = 'admin/team_form.html'
    success_url = reverse_lazy('team_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['profile'] = self.get_object().profile
        return kwargs

    def get_queryset(self):
        org = self.request.user.profile.organization
        return User.objects.filter(profile__organization=org)

class TeamMemberDeleteView(AdminRequiredMixin, DeleteView):
    model = User
    template_name = 'admin/team_confirm_delete.html'
    success_url = reverse_lazy('team_list')

    def get_queryset(self):
        org = self.request.user.profile.organization
        return User.objects.filter(profile__organization=org).exclude(id=self.request.user.id)

class SettingsForm(forms.Form):
    first_name = forms.CharField(label="Prénom", max_length=150, required=False)
    last_name = forms.CharField(label="Nom", max_length=150, required=False)
    email = forms.EmailField(label="Email", required=True)
    phone = forms.CharField(label="Téléphone Personnel", max_length=20, required=False)
    salon_name = forms.CharField(label="Nom du salon", max_length=200, required=True)
    salon_phone = forms.CharField(label="Téléphone du salon", max_length=20, required=False)
    salon_logo = forms.ImageField(label="Logo du salon", required=False)

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user')
        super().__init__(*args, **kwargs)
        
        self.fields['first_name'].initial = self.user.first_name
        self.fields['last_name'].initial = self.user.last_name
        self.fields['email'].initial = self.user.email
        
        if hasattr(self.user, 'profile'):
            self.fields['phone'].initial = self.user.profile.phone
            self.fields['salon_name'].initial = self.user.profile.organization.name
            self.fields['salon_phone'].initial = self.user.profile.organization.phone
            self.fields['salon_logo'].initial = self.user.profile.organization.logo

    def save(self):
        self.user.first_name = self.cleaned_data['first_name']
        self.user.last_name = self.cleaned_data['last_name']
        self.user.email = self.cleaned_data['email']
        self.user.save()

        if hasattr(self.user, 'profile'):
            self.user.profile.phone = self.cleaned_data['phone']
            self.user.profile.save()
            
            org = self.user.profile.organization
            org.name = self.cleaned_data['salon_name']
            org.phone = self.cleaned_data['salon_phone']
            if self.cleaned_data['salon_logo']:
                org.logo = self.cleaned_data['salon_logo']
            org.save()

from django.views.generic import FormView

class SettingsView(LoginRequiredMixin, FormView):
    template_name = 'admin/settings.html'
    form_class = SettingsForm
    success_url = reverse_lazy('settings')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.save()
        messages.success(self.request, "Vos paramètres ont été mis à jour avec succès.")
        return super().form_valid(form)

# --- GESTION DES CLIENTS ---

class OwnerListView(LoginRequiredMixin, TemplateView):
    template_name = 'admin/owner_list.html'
    login_url = '/login/'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        org = self.request.user.profile.organization
        context['owners'] = Owner.objects.filter(organization=org).annotate(
            dog_count=models.Count('dogs')
        ).order_by('-created_at')
        return context

class OwnerCreateView(LoginRequiredMixin, CreateView):
    model = Owner
    template_name = 'admin/owner_form.html'
    fields = ['full_name', 'phone', 'email', 'address', 'preferred_communication', 'status', 'notes']
    success_url = reverse_lazy('owner_list')
    login_url = '/login/'

    def form_valid(self, form):
        form.instance.organization = self.request.user.profile.organization
        return super().form_valid(form)

class OwnerUpdateView(LoginRequiredMixin, UpdateView):
    model = Owner
    template_name = 'admin/owner_form.html'
    fields = ['full_name', 'phone', 'email', 'address', 'preferred_communication', 'status', 'notes']
    success_url = reverse_lazy('owner_list')
    login_url = '/login/'

    def get_queryset(self):
        return Owner.objects.filter(organization=self.request.user.profile.organization)

class OwnerDeleteView(LoginRequiredMixin, DeleteView):
    model = Owner
    template_name = 'admin/owner_confirm_delete.html'
    success_url = reverse_lazy('owner_list')
    login_url = '/login/'

    def get_queryset(self):
        return Owner.objects.filter(organization=self.request.user.profile.organization)

# --- GESTION DES CHIENS ---

class DogListView(LoginRequiredMixin, TemplateView):
    template_name = 'admin/dog_list.html'
    login_url = '/login/'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        org = self.request.user.profile.organization
        # On récupère tous les chiens dont le propriétaire appartient à l'organisation
        context['dogs'] = Dog.objects.filter(owner__organization=org).select_related('owner').order_by('name')
        return context

class DogCreateView(LoginRequiredMixin, CreateView):
    model = Dog
    template_name = 'admin/dog_form.html'
    fields = ['owner', 'name', 'breed', 'birthdate', 'weight', 'coat_type', 'behavior', 'allergies', 'photo']
    success_url = reverse_lazy('dog_list')
    login_url = '/login/'

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        # SÉCURITÉ : On filtre la liste des propriétaires pour ne montrer que ceux du salon actuel
        org = self.request.user.profile.organization
        form.fields['owner'].queryset = Owner.objects.filter(organization=org)
        return form

class DogUpdateView(LoginRequiredMixin, UpdateView):
    model = Dog
    template_name = 'admin/dog_form.html'
    fields = ['owner', 'name', 'breed', 'birthdate', 'weight', 'coat_type', 'behavior', 'allergies', 'photo', 'is_active']
    success_url = reverse_lazy('dog_list')
    login_url = '/login/'

    def get_queryset(self):
        return Dog.objects.filter(owner__organization=self.request.user.profile.organization)

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        org = self.request.user.profile.organization
        form.fields['owner'].queryset = Owner.objects.filter(organization=org)
        return form

class DogDeleteView(LoginRequiredMixin, DeleteView):
    model = Dog
    template_name = 'admin/dog_confirm_delete.html'
    success_url = reverse_lazy('dog_list')
    login_url = '/login/'

    def get_queryset(self):
        return Dog.objects.filter(owner__organization=self.request.user.profile.organization)

# --- GESTION DES SERVICES ---

class ServiceListView(LoginRequiredMixin, TemplateView):
    template_name = 'admin/service_list.html'
    login_url = '/login/'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        org = self.request.user.profile.organization
        # On récupère tous les services actifs du salon
        context['services'] = Service.objects.filter(organization=org, is_active=True).order_by('base_price')
        return context

class ServiceCreateView(LoginRequiredMixin, CreateView):
    model = Service
    template_name = 'admin/service_form.html'
    fields = ['name', 'duration_min', 'base_price']
    success_url = reverse_lazy('service_list')
    login_url = '/login/'

    def form_valid(self, form):
        # On attache automatiquement le service à l'organisation du toiletteur
        form.instance.organization = self.request.user.profile.organization
        return super().form_valid(form)

class ServiceUpdateView(LoginRequiredMixin, UpdateView):
    model = Service
    template_name = 'admin/service_form.html'
    fields = ['name', 'duration_min', 'base_price', 'is_active']
    success_url = reverse_lazy('service_list')
    login_url = '/login/'

    def get_queryset(self):
        return Service.objects.filter(organization=self.request.user.profile.organization)

class ServiceDeleteView(LoginRequiredMixin, DeleteView):
    model = Service
    template_name = 'admin/service_confirm_delete.html'
    success_url = reverse_lazy('service_list')
    login_url = '/login/'

    def get_queryset(self):
        return Service.objects.filter(organization=self.request.user.profile.organization)

# --- GESTION DES RENDEZ-VOUS ---

class AppointmentListView(LoginRequiredMixin, TemplateView):
    template_name = 'admin/appointment_list.html'
    login_url = '/login/'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        org = user.profile.organization
        
        appointments = Appointment.objects.filter(dog__owner__organization=org)
        
        if user.profile.role != 'admin':
            appointments = appointments.filter(employee=user)
            
        context['appointments'] = appointments.order_by('-date_time')
        return context

class AppointmentCreateView(LoginRequiredMixin, CreateView):
    model = Appointment
    template_name = 'admin/appointment_form.html'
    fields = ['dog', 'service', 'employee', 'date_time', 'duration', 'status', 'notes']
    success_url = reverse_lazy('appointment_list')
    login_url = '/login/'

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        user = self.request.user
        org = user.profile.organization
        form.fields['dog'].queryset = Dog.objects.filter(owner__organization=org)
        form.fields['service'].queryset = Service.objects.filter(organization=org)
        
        # Filter employees to those in the same organization
        form.fields['employee'].queryset = User.objects.filter(profile__organization=org)
        
        if user.profile.role != 'admin':
            # Non-admins can only assign to themselves
            form.fields['employee'].initial = user
            form.fields['employee'].queryset = User.objects.filter(id=user.id)
            # We can also hide it or disable it, but filtering the queryset to only themselves is safer for now.
            
        # Customizing datetime input
        form.fields['date_time'].widget = forms.DateTimeInput(attrs={'type': 'datetime-local'})
        return form

class AppointmentUpdateView(LoginRequiredMixin, UpdateView):
    model = Appointment
    template_name = 'admin/appointment_form.html'
    fields = ['dog', 'service', 'employee', 'date_time', 'duration', 'status', 'notes']
    success_url = reverse_lazy('appointment_list')
    login_url = '/login/'

    def get_queryset(self):
        user = self.request.user
        org = user.profile.organization
        qs = Appointment.objects.filter(dog__owner__organization=org)
        if user.profile.role != 'admin':
            qs = qs.filter(employee=user)
        return qs

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        user = self.request.user
        org = user.profile.organization
        form.fields['dog'].queryset = Dog.objects.filter(owner__organization=org)
        form.fields['service'].queryset = Service.objects.filter(organization=org)
        
        # Filter employees to those in the same organization
        form.fields['employee'].queryset = User.objects.filter(profile__organization=org)
        
        if user.profile.role != 'admin':
            form.fields['employee'].queryset = User.objects.filter(id=user.id)
            
        form.fields['date_time'].widget = forms.DateTimeInput(attrs={'type': 'datetime-local'})
        return form

from django.views import View

class AppointmentStatusUpdateView(LoginRequiredMixin, View):
    def post(self, request, pk):
        appointment = Appointment.objects.get(pk=pk, dog__owner__organization=request.user.profile.organization)
        status = request.POST.get('status')
        if status in dict(Appointment.STATUS_CHOICES):
            appointment.status = status
            appointment.save()
            messages.success(request, f"Rendez-vous {appointment} mis à jour : {appointment.get_status_display()}")
        return redirect('dashboard')

class AppointmentDeleteView(LoginRequiredMixin, DeleteView):
    model = Appointment
    template_name = 'admin/appointment_confirm_delete.html'
    success_url = reverse_lazy('appointment_list')
    login_url = '/login/'

    def get_queryset(self):
        return Appointment.objects.filter(dog__owner__organization=self.request.user.profile.organization)

# --- PAGES GENERALES ---

class HomeView(TemplateView):
    template_name = 'pages/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['services'] = Service.objects.filter(is_active=True).order_by('base_price')
        return context

    def post(self, request, *args, **kwargs):
        # Récupération des données du formulaire
        name = request.POST.get('name')
        email = request.POST.get('email')
        dog_name = request.POST.get('dog_name')
        service_id = request.POST.get('service')
        
        try:
            service = Service.objects.get(id=service_id)
        except (Service.DoesNotExist, ValueError):
            messages.error(request, "Service invalide sélectionné.")
            return redirect('home')

        # Pour cet exemple simplifié, on utilise la première organisation trouvée
        # Dans un vrai SaaS, on utiliserait l'organisation liée au domaine ou à l'ID
        org = service.organization 

        # 1. Créer ou récupérer le propriétaire
        owner, created = Owner.objects.get_or_create(
            email=email,
            defaults={'full_name': name, 'organization': org, 'phone': 'À compléter'}
        )

        # 2. Créer le chien
        dog = Dog.objects.create(
            owner=owner,
            name=dog_name,
            breed="À préciser"
        )

        # 3. Créer le rendez-vous (en attente pour aujourd'hui par défaut)
        Appointment.objects.create(
            dog=dog,
            service=service,
            date_time=timezone.now() + timezone.timedelta(days=1), # Demain par défaut
            status='pending',
            notes="Demande effectuée via le site web."
        )

        return render(request, self.template_name, {
            'services': Service.objects.filter(is_active=True).order_by('base_price'),
            'success_message': f"Merci {name} ! Votre demande pour {dog_name} a été envoyée. Nous vous contacterons sur {email}."
        })

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'pages/dashboard.html'
    login_url = '/login/'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        if not hasattr(user, 'profile'):
            context['error'] = "Profil non configuré."
            return context

        profile = user.profile
        organization = profile.organization
        context['organization'] = organization
        today = timezone.now().date()
        
        appointments_base = Appointment.objects.filter(dog__owner__organization=organization)
        
        if profile.role == 'admin':
            appointments_today = appointments_base.filter(date_time__date=today)
            context['total_revenue'] = sum(app.service.base_price for app in appointments_today if app.service)
            context['today_count'] = appointments_today.count()
            # On montre tous les rendez-vous à partir d'aujourd'hui
            context['upcoming_appointments'] = appointments_base.filter(date_time__date__gte=today).order_by('date_time')[:10]
            context['chart_data'] = [30, 40, 35, 50, 49, 60, 70, 91, 125] 
        else:
            appointments_today = appointments_base.filter(date_time__date=today, employee=user)
            context['today_count'] = appointments_today.count()
            context['upcoming_appointments'] = appointments_base.filter(date_time__date__gte=today, employee=user).order_by('date_time')[:10]
            context['is_employee'] = True

        context['allergy_alerts'] = Dog.objects.filter(
            owner__organization=organization,
            appointments__date_time__date=today,
            allergies__gt=''
        ).distinct()

        return context
