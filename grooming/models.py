from django.db import models

class Proprietaire(models.Model):
    prenom = models.CharField("Prénom", max_length=100)
    nom = models.CharField("Nom", max_length=100)
    telephone = models.CharField("Téléphone", max_length=20)
    email = models.EmailField("Email", blank=True, null=True)
    adresse = models.TextField("Adresse", blank=True, null=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Propriétaire"
        verbose_name_plural = "Propriétaires"

    def __str__(self):
        return f"{self.prenom} {self.nom}"

class Chien(models.Model):
    COMPORTEMENT_CHOIX = [
        ('calme', 'Calme'),
        ('joueur', 'Joueur'),
        ('anxieux', 'Anxieux'),
        ('agressif', 'Agressif'),
    ]

    proprietaire = models.ForeignKey(Proprietaire, on_delete=models.CASCADE, related_name="chiens", verbose_name="Propriétaire")
    nom = models.CharField("Nom du chien", max_length=100)
    race = models.CharField("Race", max_length=100, blank=True)
    age = models.IntegerField("Âge", blank=True, null=True)
    poids = models.DecimalField("Poids (kg)", max_digits=5, decimal_places=2, blank=True, null=True)
    alertes_sante = models.TextField("Alertes santé (allergies, etc.)", blank=True)
    comportement = models.CharField("Comportement", max_length=20, choices=COMPORTEMENT_CHOIX, default='calme')
    photo = models.ImageField("Photo", upload_to='chiens/', blank=True, null=True)

    class Meta:
        verbose_name = "Chien"
        verbose_name_plural = "Chiens"

    def __str__(self):
        return f"{self.nom} ({self.proprietaire.nom})"

class Service(models.Model):
    nom = models.CharField("Nom du service", max_length=100)
    description = models.TextField("Description", blank=True)
    prix_estime = models.DecimalField("Prix estimé (€)", max_digits=8, decimal_places=2)

    class Meta:
        verbose_name = "Service"
        verbose_name_plural = "Services"

    def __str__(self):
        return self.nom

class RendezVous(models.Model):
    STATUT_CHOIX = [
        ('confirme', 'Confirmé'),
        ('en_cours', 'En cours'),
        ('termine', 'Terminé'),
        ('annule', 'Annulé'),
    ]

    chien = models.ForeignKey(Chien, on_delete=models.CASCADE, related_name="rendez_vous", verbose_name="Chien")
    service = models.ForeignKey(Service, on_delete=models.SET_NULL, null=True, verbose_name="Service")
    date_heure = models.DateTimeField("Date et Heure")
    statut = models.CharField("Statut", max_length=20, choices=STATUT_CHOIX, default='confirme')
    notes = models.TextField("Notes de séance", blank=True)

    class Meta:
        verbose_name = "Rendez-vous"
        verbose_name_plural = "Rendez-vous"

    def __str__(self):
        return f"{self.chien.nom} - {self.date_heure.strftime('%d/%m/%Y %H:%M')}"

class TacheToilettage(models.Model):
    rendez_vous = models.ForeignKey(RendezVous, on_delete=models.CASCADE, related_name="taches", verbose_name="Rendez-vous")
    description = models.CharField("Tâche", max_length=200)
    est_terminee = models.BooleanField("Terminée", default=False)

    class Meta:
        verbose_name = "Tâche de toilettage"
        verbose_name_plural = "Tâches de toilettage"

    def __str__(self):
        return self.description
