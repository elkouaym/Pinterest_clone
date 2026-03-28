from django.db import models
from django.conf import settings

# 1. Modèle Abonnement (Followers / Following)
class Abonnement(models.Model):
    # Shkoun li dar follow (Suiveur)
    suiveur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='mes_abonnements')
    # Shkoun li t-tbe3 (Suivi)
    suivi = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='mes_abonnes')
    date_abonnement = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.suiveur.username} s'est abonné à {self.suivi.username}"

# 2. Modèle Notification
class Notification(models.Model):
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    type = models.CharField(max_length=50) # Ex: 'like', 'comment', 'follow'
    est_lue = models.BooleanField(default=False)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification pour {self.utilisateur.username} - {self.type}"

# 3. Modèle Album (Boards dyal Pinterest)
class Album(models.Model):
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='albums_crees')
    titre = models.CharField(max_length=150)
    date_creation = models.DateTimeField(auto_now_add=True)

    # L'astuce hna: Kan-lyiwha m3a Publication li kayna f app "gallery"
    publications = models.ManyToManyField('gallery.Publication', related_name='inclus_dans_albums', blank=True)

    def __str__(self):
        return self.titre
