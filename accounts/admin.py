from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Profil

# 1. Configuration dyal l'Utilisateur
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    # Chno i-ban f'la liste dyal l'users
    list_display = ('username', 'email', 'is_staff', 'is_active')
    search_fields = ('username', 'email')

    # Ila zedti champs bhal phone awla address f CustomUser kima f l'Atelier,
    # t9der t-zidhom f fieldsets hna
    # fieldsets = UserAdmin.fieldsets + (
    #     ('Informations supplémentaires', {'fields': ('phone', 'address')}),
    # )

# 2. Configuration dyal Profil
@admin.register(Profil)
class ProfilAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'bio')
    # Bach t-9elleb b'smiyat l'user (Kandirou __ bach n-dkhlou l'champ li wast ForeignKey)
    search_fields = ('utilisateur__username', 'bio')
