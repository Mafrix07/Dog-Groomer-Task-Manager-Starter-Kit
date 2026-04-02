from django.db import models
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _

class Organization(models.Model):
    """Structure pour la vision SaaS (multi-tenant)"""
    name = models.CharField(_("Nom du salon"), max_length=200)
    logo = models.ImageField(_("Logo du salon"), upload_to='logos/', blank=True, null=True)
    phone = models.CharField(_("Téléphone du salon"), max_length=20, blank=True)
    plan = models.CharField(_("Plan tarifaire"), max_length=50, default='starter')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Administrateur'),
        ('employee', 'Employé'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='members')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='employee')
    phone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()}) - {self.organization.name}"

class Owner(models.Model):
    COMMUNICATION_CHOICES = [
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('whatsapp', 'WhatsApp'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Actif'),
        ('inactive', 'Inactif'),
        ('vip', 'VIP'),
    ]

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="owners", null=True)
    full_name = models.CharField(_("Nom complet"), max_length=200)
    phone = models.CharField(_("Téléphone"), max_length=20, unique=True)
    email = models.EmailField(_("Email"), unique=True)
    address = models.TextField(_("Adresse"), blank=True)
    preferred_communication = models.CharField(_("Canal préféré"), max_length=20, choices=COMMUNICATION_CHOICES, default='email')
    notes = models.TextField(_("Notes internes"), blank=True)
    status = models.CharField(_("Statut"), max_length=20, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name

class Dog(models.Model):
    COAT_CHOICES = [
        ('short', 'Court'),
        ('medium', 'Moyen'),
        ('long', 'Long'),
        ('curly', 'Bouclé'),
    ]
    
    BEHAVIOR_CHOICES = [
        ('calm', 'Calme'),
        ('agitated', 'Agité'),
        ('anxious', 'Anxieux'),
        ('aggressive', 'Agressif'),
    ]

    owner = models.ForeignKey(Owner, on_delete=models.CASCADE, related_name="dogs")
    name = models.CharField(_("Nom"), max_length=100)
    breed = models.CharField(_("Race"), max_length=100, blank=True)
    birthdate = models.DateField(_("Date de naissance"), null=True, blank=True)
    weight = models.DecimalField(_("Poids (kg)"), max_digits=5, decimal_places=2, null=True, blank=True)
    coat_type = models.CharField(_("Type de pelage"), max_length=20, choices=COAT_CHOICES, default='short')
    allergies = models.TextField(_("Allergies (ALERTE ROUGE)"), blank=True)
    behavior = models.TextField(_("Comportement"), choices=BEHAVIOR_CHOICES, default='calm')
    photo = models.ImageField(_("Photo"), upload_to='dogs/', blank=True, null=True)
    vaccination_date = models.DateField(_("Date vaccination"), null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} ({self.owner.full_name})"

class Service(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="services", null=True)
    name = models.CharField(_("Nom du service"), max_length=100)
    duration_min = models.PositiveIntegerField(_("Durée estimée (min)"), default=60)
    base_price = models.DecimalField(_("Prix de base (€)"), max_digits=8, decimal_places=2)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class ServiceTaskTemplate(models.Model):
    """Modèle pour définir les tâches par défaut d'un service"""
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name="task_templates")
    title = models.CharField(_("Titre de la tâche"), max_length=200)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    estimated_min = models.PositiveIntegerField(default=15)

    class Meta:
        ordering = ['order']

class Appointment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('confirmed', 'Confirmé'),
        ('in_progress', 'En cours'),
        ('completed', 'Terminé'),
        ('cancelled', 'Annulé'),
    ]

    dog = models.ForeignKey(Dog, on_delete=models.CASCADE, related_name="appointments")
    service = models.ForeignKey(Service, on_delete=models.PROTECT)
    employee = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="assigned_appointments")
    date_time = models.DateTimeField(_("Date et Heure"))
    duration = models.PositiveIntegerField(_("Durée réelle (min)"), blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.dog.name} - {self.date_time.strftime('%d/%m/%Y %H:%M')}"

class Task(models.Model):
    STATUS_CHOICES = [
        ('todo', 'À faire'),
        ('doing', 'En cours'),
        ('done', 'Terminé'),
        ('skipped', 'Ignoré'),
    ]

    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE, related_name="tasks")
    employee = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="tasks")
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='todo')
    estimated_min = models.PositiveIntegerField(default=15)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.title} ({self.appointment})"
