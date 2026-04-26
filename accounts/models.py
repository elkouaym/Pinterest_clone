from django.db import models
from django.conf import settings
from django.contrib.auth.models import AbstractUser

# 1. L'Utilisateur
class CustomUser(AbstractUser):


    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'

    def __str__(self):
        return self.username

# 2. Le Profil
class Profil(models.Model):
    # Relation OneToOne
    utilisateur = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profil')
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    couverture = models.ImageField(upload_to='couvertures/', null=True, blank=True)
    bio = models.TextField(blank=True)
    est_elite = models.BooleanField(default=False)

    def mettre_a_jour(self):
        self.save()

    def __str__(self):
        return f"Profil de {self.utilisateur.username}"
