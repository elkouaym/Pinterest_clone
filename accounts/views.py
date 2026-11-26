from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from .forms import RegisterForm, LoginForm, ProfilForm
from .models import Profil
from interactions.models import Notification
from gallery.models import Album, Publication, Enregistrement


User = get_user_model()


def register_view(request):
    if request.user.is_authenticated:
        return redirect('accueil')

    if request.method == 'POST':
        form = RegisterForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Bienvenue {user.username} ! Votre compte a été créé.")
            return redirect('profil', username=user.username)
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('accueil')

    username_ok = None   # None = pas encore soumis, True = username existe, False = introuvable
    login_error = None   # Message d'erreur précis

    if request.method == 'POST':
        username_saisi = request.POST.get('username', '').strip() 
        password_saisi = request.POST.get('password', '')

        # 1. Vérifier si le username existe
        user_exists = User.objects.filter(username=username_saisi).exists()

        if not username_saisi:
            login_error = 'username_empty'
            username_ok = False
        elif not user_exists:
            login_error = 'username_not_found'
            username_ok = False
        else:
            username_ok = True
            # 2. Le username existe → vérifier le mot de passe
            user = authenticate(request, username=username_saisi, password=password_saisi)
            if user is not None:
                login(request, user)
                messages.success(request, f"Bon retour, {user.username} !")
                next_url = request.GET.get('next', 'accueil')
                return redirect(next_url)
            else:
                login_error = 'wrong_password'

        form = LoginForm(request, data=request.POST)
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {
        'form': form,
        'username_ok': username_ok,
        'login_error': login_error,
        'username_saisi': request.POST.get('username', '') if request.method == 'POST' else '',
    })


def logout_view(request):
    logout(request)
    messages.info(request, "Vous avez été déconnecté.")
    return redirect('login')


def profil_view(request, username):
    profil_user = get_object_or_404(User, username=username)
  
    profil, created = Profil.objects.get_or_create(utilisateur=profil_user)

    # Import ici pour éviter les imports circulaires
    from gallery.models import Album, Publication, Enregistrement
    from interactions.models import Abonnement

    albums = Album.objects.filter(utilisateur=profil_user).order_by('-date_creation')
    # Publications sans album
    publications_sans_album = Publication.objects.filter(
        utilisateur=profil_user, album__isnull=True
    ).order_by('-date_creation')

    total_publications = Publication.objects.filter(utilisateur=profil_user).count()

    nb_abonnes  = Abonnement.objects.filter(suivi=profil_user).count()
    nb_abonnements = Abonnement.objects.filter(suiveur=profil_user).count()
    je_suis = (
        request.user.is_authenticated and
        request.user != profil_user and
        Abonnement.objects.filter(suiveur=request.user, suivi=profil_user).exists()
    )

    # Publications enregistrées par l'utilisateur
    from interactions.models import Like # Pour verifier si l'utilisateur a liké (optionnel ici mais utile)
    enregistrements_qs = Enregistrement.objects.filter(
        utilisateur=profil_user, album=None
    ).select_related('publication', 'publication__utilisateur')
    publications_enregistrees = [e.publication for e in enregistrements_qs]

    # Gestion de la modification du profil
    if request.method == 'POST' and request.user == profil_user:
        profil_form = ProfilForm(request.POST, request.FILES, instance=profil)
        if profil_form.is_valid():
            p = profil_form.save()
            messages.success(request, "Profil mis à jour avec succès !")
            # On utilise le nouveau username pour la redirection
            return redirect('profil', username=p.utilisateur.username)
    else:
        profil_form = ProfilForm(instance=profil)

    # Listes pour les tooltips hover
    liste_abonnes = Abonnement.objects.filter(suivi=profil_user).select_related('suiveur')[:10]
    liste_abonnements = Abonnement.objects.filter(suiveur=profil_user).select_related('suivi')[:10]

    context = {
        'profil_user': profil_user,
        'profil': profil,
        'albums': albums,
        'publications': Publication.objects.filter(utilisateur=profil_user).order_by('-date_creation'),
        'enregistrements': publications_enregistrees,
        'total_publications': total_publications,
        'profil_form': profil_form,
        'is_owner': request.user == profil_user,
        'nb_abonnes': nb_abonnes,
        'nb_abonnements': nb_abonnements,
        'je_suis': je_suis,
        'liste_abonnes': liste_abonnes,
        'liste_abonnements': liste_abonnements,
        'notifications': Notification.objects.filter(
            utilisateur=request.user,
            est_lue=False,
        ).select_related('expediteur').order_by('-date_creation')[:15] if request.user.is_authenticated else [],
    }
    return render(request, 'accounts/profil.html', context)

@login_required
def retirer_enregistrement(request, post_pk):
    if request.method == 'POST':
        from gallery.models import Enregistrement, Publication
        publication = get_object_or_404(Publication, pk=post_pk)
        Enregistrement.objects.filter(
            utilisateur=request.user,
            publication=publication,
            album=None  # enregistrement global sans album
        ).delete()
    return redirect('profil', username=request.user.username)


@login_required
def retirer_de_album(request, album_pk, post_pk):
    if request.method == 'POST':
        from gallery.models import Album, Publication, Enregistrement
        album = get_object_or_404(Album, pk=album_pk, utilisateur=request.user)
        publication = get_object_or_404(Publication, pk=post_pk)
        # Retire la publication de l'album via ForeignKey
        Publication.objects.filter(pk=post_pk, album=album).update(album=None)
        # Supprime aussi l'enregistrement lié à cet album si présent
        Enregistrement.objects.filter(
            utilisateur=request.user,
            publication=publication,
            album=album
        ).delete()
    return vc('album_detail', pk=album_pk)


# ── Pages légales & suppression de compte ───────────────────────────
from django.http import Http404
from django.contrib.auth import logout as _logout
from django.contrib.auth.decorators import login_required as _login_required
from django.views.decorators.http import require_POST
from .legal import PAGES, EDITEUR


def legal_view(request, page):
    if page not in PAGES:
        raise Http404
    return render(request, 'legal/page.html', {'page': PAGES[page], 'maj': EDITEUR['maj']})


@_login_required
@require_POST
def supprimer_compte(request):
    """Suppression définitive du compte et de toutes les données liées (CASCADE)."""
    user = request.user
    if request.POST.get('confirmation') != user.username:
        messages.error(request, "Tapez exactement votre nom d'utilisateur pour confirmer la suppression.")
        return redirect('profil', username=user.username)
    profil = getattr(user, 'profil', None)
    if profil:
        for f in (profil.avatar, profil.couverture):
            if f:
                f.delete(save=False)
    _logout(request)
    user.delete()
    messages.success(request, "Votre compte et toutes vos données ont été supprimés.")
    return redirect('accueil')
