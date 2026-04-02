import os
import django
from django.utils import timezone
from datetime import timedelta
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from grooming.models import Organization, UserProfile, Owner, Dog, Service, Appointment

def seed_db():
    print("Nettoyage de la base de données...")
    Appointment.objects.all().delete()
    Dog.objects.all().delete()
    Owner.objects.all().delete()
    Service.objects.all().delete()
    UserProfile.objects.all().delete()
    Organization.objects.all().delete()
    User.objects.all().delete()

    print("Création de l'Organisation et de l'utilisateur admin...")
    org = Organization.objects.create(name="Toutou Chic")
    
    admin_user = User.objects.create_superuser(
        username="admin", 
        email="admin@toutouchic.fr", 
        password="password123",
        first_name="Jean",
        last_name="Dupont"
    )
    UserProfile.objects.create(user=admin_user, organization=org, role='admin', phone="0601020304")

    print("Création des Services...")
    services = [
        Service.objects.create(organization=org, name="Bain Petit Chien", duration_min=45, base_price=35.00),
        Service.objects.create(organization=org, name="Bain Grand Chien", duration_min=60, base_price=50.00),
        Service.objects.create(organization=org, name="Coupe aux ciseaux", duration_min=90, base_price=65.00),
        Service.objects.create(organization=org, name="Tonte complète", duration_min=75, base_price=55.00),
        Service.objects.create(organization=org, name="Coupe griffes", duration_min=15, base_price=10.00),
    ]

    print("Création des Clients et Chiens...")
    clients_data = [
        {"name": "Alice Martin", "email": "alice@email.com", "phone": "0611223344", "dogs": [("Max", "Golden Retriever", "medium", "calm"), ("Bella", "Caniche", "curly", "agitated")]},
        {"name": "Bernard Dubois", "email": "bernard@email.com", "phone": "0622334455", "dogs": [("Rocky", "Bouledogue", "short", "anxious")]},
        {"name": "Céline Leroy", "email": "celine@email.com", "phone": "0633445566", "dogs": [("Luna", "Chihuahua", "short", "calm")]},
        {"name": "Damien Roux", "email": "damien@email.com", "phone": "0644556677", "dogs": [("Rex", "Berger Allemand", "long", "aggressive")]},
    ]

    dogs_created = []
    
    for c in clients_data:
        owner = Owner.objects.create(
            organization=org,
            full_name=c["name"],
            email=c["email"],
            phone=c["phone"],
            address="123 Rue des Chiens",
            status="active"
        )
        for d in c["dogs"]:
            dog = Dog.objects.create(
                owner=owner,
                name=d[0],
                breed=d[1],
                coat_type=d[2],
                behavior=d[3],
                weight=random.randint(5, 30)
            )
            dogs_created.append(dog)

    print("Création des Rendez-vous...")
    now = timezone.now()
    # Past appointments
    for _ in range(5):
        Appointment.objects.create(
            dog=random.choice(dogs_created),
            service=random.choice(services),
            employee=admin_user,
            date_time=now - timedelta(days=random.randint(1, 10)),
            status='completed'
        )
    # Today's appointments
    for _ in range(3):
        Appointment.objects.create(
            dog=random.choice(dogs_created),
            service=random.choice(services),
            employee=admin_user,
            date_time=now + timedelta(hours=random.randint(1, 5)),
            status='confirmed'
        )
    # Future appointments
    for _ in range(7):
        Appointment.objects.create(
            dog=random.choice(dogs_created),
            service=random.choice(services),
            employee=admin_user,
            date_time=now + timedelta(days=random.randint(1, 14)),
            status='pending'
        )

    print("Base de données initialisée avec succès !")
    print("Vous pouvez vous connecter avec : admin / password123")

if __name__ == '__main__':
    seed_db()
