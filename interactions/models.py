from django.db import models
from django.conf import settings


# 1. Abonnement (Followers / Following)
class Abonnement(models.Model):
    suiveur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='mes_abonnements'
    )
    suivi = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='mes_abonnes'
    )
    date_abonnement = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('suiveur', 'suivi')

    def __str__(self):
        return f"{self.suiveur.username} → {self.suivi.username}"


# 2. Like
class Like(models.Model):
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='likes'
    )
    publication = models.ForeignKey(
        'gallery.Publication',
        on_delete=models.CASCADE,
        related_name='likes'
    )
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('utilisateur', 'publication')

    def __str__(self):
        return f"{self.utilisateur.username} ♥ {self.publication.titre}"


# 3. Commentaire (moved here for cohesion; gallery.Commentaire still exists but we link here)

# 4. Notification
class Notification(models.Model):
    TYPE_CHOICES = [
        ('like', 'J\'aime'),
        ('comment', 'Commentaire'),
        ('follow', 'Abonnement'),
    ]
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    expediteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications_envoyees'
    )
    type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    message = models.TextField(blank=True)
    lien = models.CharField(max_length=500, blank=True)
    est_lue = models.BooleanField(default=False)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_creation']

    def __str__(self):
        return f"Notif pour {self.utilisateur.username} — {self.type}"


# 5. Album (Boards)
class Album(models.Model):
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='albums_crees'
    )
    nom = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    couverture = models.ImageField(upload_to='albums/', null=True, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    publications = models.ManyToManyField(
        'gallery.Publication',
        related_name='inclus_dans_albums',
        blank=True
    )

    def __str__(self):
        return self.nom
