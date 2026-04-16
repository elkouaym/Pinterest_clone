from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Profil

# 1. Configuration pour l'Utilisateur
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'is_staff', 'is_active')
    search_fields = ('username', 'email')


# 2. Configuration Profil
@admin.register(Profil)
class ProfilAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'bio')
    # _ pour foreign key
    search_fields = ('utilisateur__username', 'bio')
