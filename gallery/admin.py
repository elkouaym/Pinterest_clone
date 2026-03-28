from django.contrib import admin
from .models import Tag, Publication, Commentaire # Importeri les modèles dyalk

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('nom',)

@admin.register(Publication)
class PublicationAdmin(admin.ModelAdmin):
    # Chno bghiti yban f la liste (kima f'l'Atelier page 3)
    list_display = ('titre', 'utilisateur', 'date_creation', 'couleur_dominante')
    # Bach t'filtrer b'l'user wla date
    list_filter = ('utilisateur', 'date_creation')
    # Bach t'chercher b'titre wla description
    search_fields = ('titre', 'description')

@admin.register(Commentaire)
class CommentaireAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'publication', 'date_creation')
