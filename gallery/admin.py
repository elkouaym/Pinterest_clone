from django.contrib import admin
from .models import Tag, Publication, Commentaire

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('nom',)

@admin.register(Publication)
class PublicationAdmin(admin.ModelAdmin):

    list_display = ('titre', 'utilisateur', 'date_creation', 'couleur_dominante')
    list_filter = ('utilisateur', 'date_creation','couleur_dominante')
    search_fields = ('titre','description')

@admin.register(Commentaire)
class CommentaireAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'publication', 'date_creation')
