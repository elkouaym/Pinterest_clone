import requests
import math
from django.db import models
from django.conf import settings
from colorthief import ColorThief


def get_closest_color_name(rgb_tuple):
    base_colors = {
        'Rouge': (200, 20, 20),
        'Vert': (34, 139, 34),
        'Bleu': (30, 144, 255),
        'Noir': (15, 15, 15),
        'Blanc': (240, 240, 240),
        'Jaune': (255, 215, 0),
        'Gris': (140, 140, 140),
        'Orange': (255, 140, 0)
    }
    min_distance = float('inf')
    closest_name = None
    for name, base_rgb in base_colors.items():
        distance = math.sqrt(
            (rgb_tuple[0] - base_rgb[0]) ** 2 +
            (rgb_tuple[1] - base_rgb[1]) ** 2 +
            (rgb_tuple[2] - base_rgb[2]) ** 2
        )
        if distance < min_distance:
            min_distance = distance
            closest_name = name
    return closest_name


class Tag(models.Model):
    nom = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.nom


class Publication(models.Model):
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='publications')
    titre = models.CharField(max_length=250, verbose_name="Titre")
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='publications/')
    album = models.ForeignKey('Album', on_delete=models.SET_NULL, null=True, blank=True, related_name='publications')
    couleur_dominante = models.CharField(max_length=50, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    tags = models.ManyToManyField(Tag, related_name='publications', blank=True)

    def __str__(self):
        return self.titre

    @property
    def css_color(self):
        colors_map = {
            'Rouge': '#ff0000', 'Vert': '#228b22', 'Bleu': '#1e90ff',
            'Noir': '#0f0f0f', 'Blanc': '#ffffff', 'Jaune': '#ffd700',
            'Gris': '#8c8c8c', 'Orange': '#ff8c00'
        }
        return colors_map.get(self.couleur_dominante, 'transparent')

    def save(self, *args, **kwargs):
        if self.image and not self.couleur_dominante:
            try:
                ct = ColorThief(self.image.file)
                dominant_color = ct.get_color(quality=1)
                self.couleur_dominante = get_closest_color_name(dominant_color)
            except Exception as e:
                print(f"Erreur couleur: {e}")
        super().save(*args, **kwargs)

    def generer_tags_ia(self):
        try:
            api_key = 'acc_eabebbede995e05'
            api_secret = 'a95275a649533f1aaccf93cb4470950b'
            self.image.open('rb')
            response = requests.post(
                'https://api.imagga.com/v2/tags',
                auth=(api_key, api_secret),
                files={'image': self.image.file}
            )
            self.image.close()
            if response.status_code == 200:
                for tag_data in response.json()['result']['tags'][:3]:
                    nom_du_tag = tag_data['tag']['en'].capitalize()
                    tag_obj, _ = Tag.objects.get_or_create(nom=nom_du_tag)
                    self.tags.add(tag_obj)
        except Exception as e:
            print(f"Erreur IA: {e}")


class Album(models.Model):
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='albums')
    nom = models.CharField(max_length=200, verbose_name="Nom de l'album")
    description = models.TextField(blank=True, verbose_name="Description")
    couverture = models.ImageField(upload_to='albums/couvertures/', null=True, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nom} — {self.utilisateur.username}"

    @property
    def nombre_publications(self):
        return self.publications_enregistrees.count()

    @property
    def image_couverture(self):
        if self.couverture:
            return self.couverture.url
        premiere = self.publications.first()
        if premiere:
            return premiere.image.url
        return None

    class Meta:
        ordering = ['-date_creation']
        verbose_name = 'Album'
        verbose_name_plural = 'Albums'


class Commentaire(models.Model):
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    publication = models.ForeignKey(Publication, on_delete=models.CASCADE, related_name='commentaires')
    contenu = models.TextField()
    date_creation = models.DateTimeField(auto_now_add=True)


class Enregistrement(models.Model):
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='enregistrements')
    publication = models.ForeignKey(Publication, on_delete=models.CASCADE, related_name='enregistrements')
    album = models.ForeignKey(Album, on_delete=models.CASCADE, null=True, blank=True, related_name='publications_enregistrees')
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('utilisateur', 'publication', 'album')
        ordering = ['-date_creation']
        verbose_name = 'Enregistrement'
        verbose_name_plural = 'Enregistrements'

    def __str__(self):
        return f"{self.utilisateur.username} a enregistré {self.publication.titre}"
