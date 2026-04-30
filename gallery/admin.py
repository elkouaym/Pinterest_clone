from django.contrib import admin
from .models import Tag, Publication, Commentaire, Album

@admin.register(Album)
class AlbumAdmin(admin.ModelAdmin):
    list_display = ('nom', 'utilisateur', 'date_creation')
    list_filter = ('date_creation', 'utilisateur')
    search_fields = ('nom', 'utilisateur__username')

    def nombre_publications(self, obj):
        return obj.publications.count()
    nombre_publications.short_description = 'Nombre de photos'

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('nom',)

@admin.register(Publication)
class PublicationAdmin(admin.ModelAdmin):

    list_display = ('titre', 'utilisateur', 'date_creation', 'couleur_dominante')
    list_filter = ('utilisateur', 'date_creation','couleur_dominante')
    search_fields = ('titre','description')

    def get_exclude(self, request, obj=None):
        if obj is None:
            # Ila knti k-t-zid tswira jdida (Ajouter): Khebbé l'cadre dyal Tags
            return ('tags',)
        # Ila knti k-t-modifier tswira qdima: Biyen l'cadre bach t-qder t-mse7 awla t-zid
        return ()

    def save_related(self, request, form, formsets, change):
        # 1. Khlli l'admin y-dir khedmtou l'3adiya (y-sauvegardi w y-messa7 ila bgha)
        super().save_related(request, form, formsets, change)

        # 2. Mn b3d ma salat l'Admin, l'mchaar ghadi d-dir khedmetha!
        # change=False kat3ni had l'Publication jdida (Ajouter machi Modifier)
        if not change:
            form.instance.generer_tags_ia()

@admin.register(Commentaire)
class CommentaireAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'publication', 'date_creation')
