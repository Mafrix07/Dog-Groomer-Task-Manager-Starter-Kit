# 🐶 Dog Groomer Task Manager – Starter Kit

**Un gestionnaire de tâches et de clients prêt à l'emploi pour les salons de toilettage canin.**

Ce projet est un **"Starter Kit"** conçu pour aider les toiletteurs indépendants et les gérants de salons à digitaliser leur activité. Il offre une base solide, propre et facilement extensible, idéale pour être revendue ou personnalisée.

---

## 🚀 Fonctionnalités (MVP)

- **Gestion des Clients (CRM) :** Suivi détaillé des propriétaires et de leurs coordonnées.
- **Fiches Chiens :** Dossier complet par animal (race, âge, poids, alertes santé/allergies, comportement).
- **Planification :** Système de prise de rendez-vous lié aux services.
- **Catalogue de Services :** Gestion des prestations (Bain, Coupe, Tonte, etc.) avec prix estimés.
- **Checklist de Toilettage :** Suivi des étapes de chaque prestation en temps réel.
- **Interface Responsive :** Utilisable sur tablette, smartphone et ordinateur.

---

## 🛠️ Stack Technique

- **Backend :** Python 3.13+ / Django 6.0
- **Base de données :** PostgreSQL (robuste et scalable)
- **Frontend :** HTML5, CSS3, Bootstrap 5 (via Django Crispy Forms)
- **Gestion d'images :** Pillow (pour les photos des chiens)

---

## 📦 Installation

### 1. Cloner le projet
```bash
git clone https://github.com/votre-username/dog_groomer_manager.git
cd dog_groomer_manager
```

### 2. Créer l'environnement virtuel
```bash
python -m venv venv
# Sur Windows
.\venv\Scripts\activate
# Sur Mac/Linux
source venv/bin/activate
```

### 3. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 4. Configuration de la base de données
Assurez-vous d'avoir une instance **PostgreSQL** active et créez une base de données. Mettez à jour les informations dans `config/settings.py` :
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'votre_nom_db',
        'USER': 'votre_utilisateur',
        'PASSWORD': 'votre_mot_de_passe',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### 5. Migrations et Superutilisateur
```bash
python manage.py migrate
python manage.py createsuperuser
```

### 6. Lancer le serveur
```bash
python manage.py runserver
```

---

## 💰 Pourquoi ce Starter Kit ?

Ce projet a été conçu pour être listé sur des plateformes comme **SideProjectors**. 
- **Code Propre :** Variables et modèles en français pour une compréhension immédiate du métier.
- **Niche Précise :** Répond à un besoin réel des petits commerces.
- **Prêt pour le SaaS :** La structure peut facilement être adaptée pour devenir une application par abonnement.

---

## 📝 Licence
Ce projet est sous licence MIT. Libre à vous de le modifier et de le revendre.
