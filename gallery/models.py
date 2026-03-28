from django.db import models
from django.conf import settings

# Modèle Tag (kima f'l'image dyalk)
class Tag(models.Model):
    nom = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.nom

# Modèle Publication (Le cœur du projet)
class Publication(models.Model):
    # Relation avec l'User
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='publications')
    titre = models.CharField(max_length=250, verbose_name="Titre")
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='publications/')
    # L'innovation
    couleur_dominante = models.CharField(max_length=7, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    # ManyToMany avec les Tags
    tags = models.ManyToManyField(Tag, related_name='publications', blank=True)

    def __str__(self):
        return self.titre

# Modèle Commentaire
class Commentaire(models.Model):
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    publication = models.ForeignKey(Publication, on_delete=models.CASCADE, related_name='commentaires')
    contenu = models.TextField()
    date_creation = models.DateTimeField(auto_now_add=True)
