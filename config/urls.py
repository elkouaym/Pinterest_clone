from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

# Gallery views
from gallery.views import (
    test_view, publication_detail, ajouter_publication,
    modifier_publication, supprimer_publication,
    creer_album, album_detail, modifier_album, supprimer_album,
    get_user_albums, enregistrer_publication,
)

# Accounts views
from accounts.views import register_view, login_view, logout_view, profil_view

urlpatterns = [
    path('admin/', admin.site.urls),

    # --- Accueil ---
    path('', test_view, name='accueil'),

    # --- Authentification ---
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('register/', register_view, name='register'),

    # --- Profil ---
    path('profil/<str:username>/', profil_view, name='profil'),

    # --- Publications ---
    path('publication/<int:pk>/', publication_detail, name='publication_detail'),
    path('ajouter/', ajouter_publication, name='ajouter_publication'),
    path('publication/<int:pk>/modifier/', modifier_publication, name='modifier_publication'),
    path('publication/<int:pk>/supprimer/', supprimer_publication, name='supprimer_publication'),

    # --- Albums ---
    path('album/creer/', creer_album, name='creer_album'),
    path('album/<int:pk>/', album_detail, name='album_detail'),
    path('album/<int:pk>/modifier/', modifier_album, name='modifier_album'),
    path('album/<int:pk>/supprimer/', supprimer_album, name='supprimer_album'),
    
    # --- API Enregistrements ---
    path('api/albums/', get_user_albums, name='api_get_albums'),
    path('api/publication/<int:pk>/enregistrer/', enregistrer_publication, name='api_enregistrer_publication'),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
