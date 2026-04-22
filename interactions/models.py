from django.db import models
from django.conf import settings

# 1. Modèle Abonnement (Followers / Following)
class Abonnement(models.Model):

    suiveur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='mes_abonnements')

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
    nom = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    couverture = models.ImageField(upload_to='albums/', null=True, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    publications = models.ManyToManyField('gallery.Publication', related_name='inclus_dans_albums', blank=True)

    def __str__(self):
        return self.nom
