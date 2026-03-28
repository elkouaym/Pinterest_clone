from django.db import models
from django.conf import settings
from django.contrib.auth.models import AbstractUser

# 1. L'Utilisateur (Kima f'l'Atelier)
class CustomUser(AbstractUser):
    # AbstractUser fih déjà: username, email, password [cite: 502]

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'

    def __str__(self):
        return self.username

# 2. Le Profil (Kima f'l'diagramme dyalk)
class Profil(models.Model):
    # Relation OneToOne: Koul User 3ndo Profil wa7ed
    utilisateur = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profil')
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    bio = models.TextField(blank=True)

    def mettre_a_jour(self):
        self.save()

    def __str__(self):
        return f"Profil de {self.utilisateur.username}"
