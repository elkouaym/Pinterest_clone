from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Gallery views
from gallery.views import (
    test_view, publication_detail, ajouter_publication,
    modifier_publication, supprimer_publication,
    creer_album, album_detail, modifier_album, supprimer_album, supprimer_enregistrement,
    get_user_albums,enregistrer_publication
)

# Accounts views
from accounts.views import register_view, login_view, logout_view, profil_view,retirer_de_album,retirer_enregistrement, legal_view, supprimer_compte

# Interactions views
from interactions.views import (
    toggle_like, ajouter_commentaire, supprimer_commentaire,
    toggle_follow, enregistrer_publication, supprimer_de_album,
    notifications_json, marquer_notifications_lues, marquer_une_notification_lue,
)

urlpatterns = [
    path('django-admin/', admin.site.urls),
    path('admin/', include('dashboard.urls')),

    # --- Accueil ---
    path('', test_view, name='accueil'),

    # --- Authentification ---
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('register/', register_view, name='register'),

    # --- Légal & données personnelles ---
    path('legal/<str:page>/', legal_view, name='legal'),
    path('compte/supprimer/', supprimer_compte, name='supprimer_compte'),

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
    path('album/json/', get_user_albums, name='get_user_albums'),
    path('album/<int:album_pk>/retirer/<int:pub_pk>/', supprimer_enregistrement, name='supprimer_enregistrement'),
    path('album/<int:album_pk>/retirer/<int:post_pk>/', retirer_de_album, name='retirer_de_album'),
path('enregistrement/<int:post_pk>/retirer/', retirer_enregistrement, name='retirer_enregistrement'),

    # --- Interactions sociales ---
    path('like/<int:pk>/', toggle_like, name='toggle_like'),
    path('commentaire/<int:pk>/ajouter/', ajouter_commentaire, name='ajouter_commentaire'),
    path('commentaire/<int:cid>/supprimer/', supprimer_commentaire, name='supprimer_commentaire'),
    path('follow/<str:username>/', toggle_follow, name='toggle_follow'),
    path('enregistrer/<int:pk>/', enregistrer_publication, name='enregistrer_publication'),
    path('supprimer-album/<int:pk>/', supprimer_de_album, name='supprimer_de_album'),
    path('notifications/json/', notifications_json, name='notifications_json'),
    path('notifications/lire/', marquer_notifications_lues, name='marquer_notifications_lues'),
    path('notifications/lire/<int:pk>/', marquer_une_notification_lue, name='marquer_une_notification_lue'),

    path('publication/<int:pk>/enregistrer/', enregistrer_publication, name='enregistrer_publication'),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
