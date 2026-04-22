import requests
import math
from django.db import models
from django.conf import settings
from colorthief import ColorThief



# 1. Algorithme d'Intelligence des Couleurs
def get_closest_color_name(rgb_tuple):
    # Les couleurs de base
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
        # Formule de la distance Euclidienne en 3D (R, G, B)
        distance = math.sqrt(
            (rgb_tuple[0] - base_rgb[0]) ** 2 +
            (rgb_tuple[1] - base_rgb[1]) ** 2 +
            (rgb_tuple[2] - base_rgb[2]) ** 2
        )
        if distance < min_distance:
            min_distance = distance
            closest_name = name

    return closest_name



# 2. Modèles de l'Application Gallery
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

    # max_length  50 pour que il accepte "Rouge", "Vert", etc.
    couleur_dominante = models.CharField(max_length=50, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    tags = models.ManyToManyField(Tag, related_name='publications', blank=True)

    def __str__(self):
        return self.titre

    @property
    def css_color(self):
        colors_map = {
            'Rouge': '#ff0000',
            'Vert': '#228b22',
            'Bleu': '#1e90ff',
            'Noir': '#0f0f0f',
            'Blanc': '#ffffff',
            'Jaune': '#ffd700',
            'Gris': '#8c8c8c',
            'Orange': '#ff8c00'
        }
        return colors_map.get(self.couleur_dominante, 'transparent')

    # L'INNOVATION: Extraction et Classement Automatique
    def save(self, *args, **kwargs):
        if self.image and not self.couleur_dominante:
            try:
                # 1. Lecture de l'image en mémoire
                ct = ColorThief(self.image.file)
                # 2. Extraction du RGB dominant
                dominant_color = ct.get_color(quality=1)
                # 3. Calcul mathématique de la couleur la plus proche
                color_category = get_closest_color_name(dominant_color)
                # 4. Affectation au champ
                self.couleur_dominante = color_category
            except Exception as e:
                print(f"Erreur dans l'extraction de couleur: {e}")

        # Sauvegarde finale dans la DB
        super().save(*args, **kwargs)

    def generer_tags_ia(self):
        print("\n====== 🤖 DEBUG IA COMMENCE ======")
        try:
            api_key = 'acc_eabebbede995e05'
            api_secret = 'a95275a649533f1aaccf93cb4470950b'
            print("1. Swaret d'l'API mzyanin.")

            # L'ASTUCE HNA: Tariqa s7i7a w madmouna bach t-9ra tswira f'Django bla mouchkil dyal Path
            self.image.open('rb')
            print("2. Tswira t-7ellat f'PC w waaaajda t-sifet.")

            response = requests.post(
                'https://api.imagga.com/v2/tags',
                auth=(api_key, api_secret),
                files={'image': self.image.file}
            )
            self.image.close() # N-seddou l'fichier mn b3d ma t-sifet

            print(f"3. Jawab d'Imagga wssel: Code {response.status_code}")

            if response.status_code == 200:
                data = response.json()
                top_3_tags = data['result']['tags'][:3]
                print(f"4. Tags li lqina: {top_3_tags}")

                for tag_data in top_3_tags:
                    nom_du_tag = tag_data['tag']['en'].capitalize()
                    tag_obj, created = Tag.objects.get_or_create(nom=nom_du_tag)
                    self.tags.add(tag_obj)
                print("5. ✅ Les tags t-saybou f'DB w t-lesqou f'tswira b'naja7!")
            else:
                print(f"⚠️ ERREUR IMAGGA: {response.text}")

        except Exception as e:
            print(f"❌ ERREUR GRAVE F'L'CODE: {e}")

        print("====== 🏁 DEBUG IA SALA ======\n")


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
        return self.publications.count()

    @property
    def image_couverture(self):
        """Retourne la couverture ou la 1ère image de l'album"""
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
