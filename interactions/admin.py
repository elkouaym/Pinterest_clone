from django.contrib import admin
from .models import Abonnement, Notification, Album

# 1. Configuration dyal Abonnement (Followers)
@admin.register(Abonnement)
class AbonnementAdmin(admin.ModelAdmin):
    list_display = ('suiveur', 'suivi', 'date_abonnement')
    list_filter = ('date_abonnement',)
    search_fields = ('suiveur__username', 'suivi__username')

# 2. Configuration dyal Notification
@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    # 'est_lue' ghat-ban b7al icône (✅ awla ❌)
    list_display = ('utilisateur', 'type', 'est_lue', 'date_creation')
    list_filter = ('type', 'est_lue', 'date_creation')
    search_fields = ('utilisateur__username',)

# 3. Configuration dyal Album (Boards)
@admin.register(Album)
class AlbumAdmin(admin.ModelAdmin):
    list_display = ('titre', 'utilisateur', 'date_creation')
    list_filter = ('date_creation', 'utilisateur')
    search_fields = ('titre', 'utilisateur__username')

    # Hadi l'innovation f l'admin: kat-red ManyToMany sahel f l'utilisation
    filter_horizontal = ('publications',)
