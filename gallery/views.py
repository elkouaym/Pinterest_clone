import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from interactions.models import Notification
from .forms import AlbumForm, PublicationForm
from .models import Album, Enregistrement, Publication


def _notifications_context(request):
    if request.user.is_authenticated:
        notifications = (
            Notification.objects.filter(utilisateur=request.user, est_lue=False)
            .select_related("expediteur")
            .order_by("-date_creation")[:15]
        )
    else:
        notifications = []
    return {"notifications": notifications}


def test_view(request):
    tag_demande = request.GET.get("tag")
    recherche = request.GET.get("q")

    tous_les_posts = Publication.objects.all().order_by(
        "-utilisateur__profil__est_elite", "-date_creation"
    )

    if tag_demande:
        tous_les_posts = tous_les_posts.filter(tags__nom=tag_demande)

    if recherche:
        tous_les_posts = tous_les_posts.filter(
            Q(titre__icontains=recherche)
            | Q(description__icontains=recherche)
            | Q(tags__nom__icontains=recherche)
            | Q(couleur_dominante__icontains=recherche)
        ).distinct()

    # Build per-post saved & liked state
    user_albums = []
    post_saved_state = {}
    liked_post_ids = []
    
    if request.user.is_authenticated:
        user_albums = list(Album.objects.filter(utilisateur=request.user).order_by("-date_creation"))
        post_pks = [p.pk for p in tous_les_posts]
        
        # Saved state
        # ... (existing logic for saved state if needed, but I'll focus on likes)
        from interactions.models import Like
        liked_post_ids = list(Like.objects.filter(utilisateur=request.user, publication_id__in=post_pks).values_list('publication_id', flat=True))

        enregistrements = (
            Enregistrement.objects.filter(
                utilisateur=request.user,
                publication_id__in=post_pks,
            ).values("publication_id", "album_id")
        )
        for enr in enregistrements:
            pub_pk = enr["publication_id"]
            if pub_pk not in post_saved_state:
                post_saved_state[pub_pk] = {"is_simple": False, "album_ids": []}
            if enr["album_id"] is None:
                post_saved_state[pub_pk]["is_simple"] = True
            else:
                post_saved_state[pub_pk]["album_ids"].append(enr["album_id"])

    # Serialize with string keys (JS dataset always returns strings)
    post_saved_state_str_keys = {str(k): v for k, v in post_saved_state.items()}

    context = {
        "posts": tous_les_posts,
        "tag_actif": tag_demande,
        "recherche_active": recherche,
        "user_albums": user_albums,
        "post_saved_state_json": json.dumps(post_saved_state_str_keys),
        "liked_post_ids": liked_post_ids,
    }
    context.update(_notifications_context(request))
    return render(request, "gallery/index.html", context)


def publication_detail(request, pk):
    post = get_object_or_404(Publication, pk=pk)
    commentaires = post.commentaires.all().order_by("date_creation")
    nb_likes = post.likes.count()
    user_a_like = (
        request.user.is_authenticated
        and post.likes.filter(utilisateur=request.user).exists()
    )

    from interactions.models import Abonnement

    je_suis = (
        request.user.is_authenticated
        and request.user != post.utilisateur
        and Abonnement.objects.filter(
            suiveur=request.user, suivi=post.utilisateur
        ).exists()
    )

    likers = [
        like.utilisateur
        for like in post.likes.all().select_related("utilisateur").order_by("-pk")[:5]
    ]

    is_saved = (
        request.user.is_authenticated
        and post.enregistrements.filter(utilisateur=request.user).exists()
    )

    user_albums = []
    saved_album_ids = []
    if request.user.is_authenticated:
        user_albums = Album.objects.filter(utilisateur=request.user).order_by(
            "-date_creation"
        )
        saved_album_ids = list(
            post.enregistrements.filter(utilisateur=request.user)
            .exclude(album__isnull=True)
            .values_list("album_id", flat=True)
        )

    all_likers = post.likes.all().select_related("utilisateur").order_by("-date_creation")

    context = {
        "post": post,
        "commentaires": commentaires,
        "nb_likes": nb_likes,
        "user_a_like": user_a_like,
        "je_suis": je_suis,
        "likers": likers,
        "is_saved": is_saved,
        "all_likers": all_likers,
        "user_albums": user_albums,
        "saved_album_ids": saved_album_ids,
    }
    context.update(_notifications_context(request))
    return render(request, "gallery/detail.html", context)


@login_required(login_url="/login/")
def ajouter_publication(request):
    if request.method == "POST":
        form = PublicationForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            nouvelle_pub = form.save(commit=False)
            nouvelle_pub.utilisateur = request.user
            nouvelle_pub.save()
            form.save_m2m()
            nouvelle_pub.generer_tags_ia()
            return redirect("accueil")
    else:
        form = PublicationForm(user=request.user)
    context = {"form": form}
    context.update(_notifications_context(request))
    return render(request, "gallery/ajouter.html", context)


@login_required(login_url="/login/")
def modifier_publication(request, pk):
    post = get_object_or_404(Publication, pk=pk)
    if request.user != post.utilisateur:
        raise PermissionDenied()
    if request.method == "POST":
        form = PublicationForm(
            request.POST, request.FILES, instance=post, user=request.user
        )
        if form.is_valid():
            form.save()
            return redirect("publication_detail", pk=post.pk)
    else:
        form = PublicationForm(instance=post, user=request.user)
    context = {"form": form, "post": post}
    context.update(_notifications_context(request))
    return render(request, "gallery/modifier.html", context)


@login_required(login_url="/login/")
def supprimer_publication(request, pk):
    post = get_object_or_404(Publication, pk=pk)
    if request.user != post.utilisateur:
        raise PermissionDenied()
    if request.method == "POST":
        post.delete()
        return redirect("accueil")
    return redirect("publication_detail", pk=post.pk)


@login_required(login_url="/login/")
def creer_album(request):
    if request.method == "POST":
        form = AlbumForm(request.POST, request.FILES)
        if form.is_valid():
            album = form.save(commit=False)
            album.utilisateur = request.user
            album.save()
            return redirect("album_detail", pk=album.pk)
    else:
        form = AlbumForm()
    context = {"form": form}
    context.update(_notifications_context(request))
    return render(request, "gallery/creer_album.html", context)


def album_detail(request, pk):
    album = get_object_or_404(Album, pk=pk)

    if request.method == "POST":
        if request.user != album.utilisateur:
            raise PermissionDenied()

        action = request.POST.get("action")

        if action == "add_existing_to_album":
            selected_ids = request.POST.getlist("existing_publication_ids")
            if selected_ids:
                for pub_id in selected_ids:
                    pub = get_object_or_404(Publication, pk=pub_id, utilisateur=request.user)
                    Enregistrement.objects.get_or_create(
                        utilisateur=request.user,
                        publication=pub,
                        album=album
                    )
                messages.success(request, "Photos ajoutees a cet album.")
            else:
                messages.info(request, "Selectionnez au moins une photo.")
            return redirect("album_detail", pk=album.pk)

        if action == "remove_from_album":
            publication_id = request.POST.get("publication_id")
            if publication_id:
                Enregistrement.objects.filter(
                    publication_id=publication_id,
                    album=album,
                    utilisateur=request.user,
                ).delete()
                messages.success(request, "Photo retiree de l'album.")
            return redirect("album_detail", pk=album.pk)

    enregistrements_album = Enregistrement.objects.filter(
        album=album
    ).select_related('publication', 'publication__utilisateur').order_by("-date_creation")

    publications_ids = [e.publication.pk for e in enregistrements_album]

    available_publications = (
        Publication.objects.filter(utilisateur=album.utilisateur)
        .exclude(pk__in=publications_ids)
        .order_by("-date_creation")
    )

    context = {
        "album": album,
        "enregistrements": enregistrements_album,
        "available_publications": available_publications,
        "is_owner": request.user == album.utilisateur,
    }
    context.update(_notifications_context(request))
    return render(request, "gallery/album_detail.html", context)


@login_required(login_url="/login/")
def modifier_album(request, pk):
    album = get_object_or_404(Album, pk=pk)
    if request.user != album.utilisateur:
        raise PermissionDenied()
    if request.method == "POST":
        form = AlbumForm(request.POST, request.FILES, instance=album)
        if form.is_valid():
            form.save()
            return redirect("album_detail", pk=album.pk)
    else:
        form = AlbumForm(instance=album)
    context = {"form": form, "album": album}
    context.update(_notifications_context(request))
    return render(request, "gallery/creer_album.html", context)


@login_required(login_url="/login/")
def supprimer_album(request, pk):
    album = get_object_or_404(Album, pk=pk)
    if request.user != album.utilisateur:
        raise PermissionDenied()
    if request.method == "POST":
        owner_username = album.utilisateur.username
        album.delete()
        return redirect("profil", username=owner_username)
    return redirect("album_detail", pk=pk)


@login_required(login_url="/login/")
def supprimer_enregistrement(request, pub_pk, album_pk):
    album = get_object_or_404(Album, pk=album_pk, utilisateur=request.user)
    enregistrement = get_object_or_404(Enregistrement, album=album, publication__pk=pub_pk)

    if request.method == "POST":
        enregistrement.delete()
        if request.headers.get("x-requested-with") == "XMLHttpRequest":
            return JsonResponse({"status": "deleted"})
        return redirect("album_detail", pk=album_pk)

    return redirect("album_detail", pk=album_pk)


@login_required(login_url="/login/")
def get_user_albums(request):
    albums = Album.objects.filter(utilisateur=request.user).values("id", "nom")
    return JsonResponse({"albums": list(albums)})

@login_required(login_url="/login/")
def enregistrer_publication(request, pk):
    post = get_object_or_404(Publication, pk=pk)

    if request.method == "POST":
        action = request.POST.get("save_action")

        # Option A : Enregistrement simple (Sans album)
        if action == "simple":
            Enregistrement.objects.get_or_create(
                utilisateur=request.user,
                publication=post,
                album=None
            )
            messages.success(request, "Publication enregistrée.")

        # Option B : Enregistrer dans un album existant
        elif action == "album":
            album_id = request.POST.get("album_id")
            if album_id:
                album = get_object_or_404(Album, pk=album_id, utilisateur=request.user)
                Enregistrement.objects.get_or_create(
                    utilisateur=request.user,
                    publication=post,
                    album=album
                )
                messages.success(request, f"Enregistrée dans l'album : {album.nom}")

        # Option C : Créer un nouvel album et y enregistrer la publication
        elif action == "new_album":
            nom_album = request.POST.get("nouveau_album")
            if nom_album:
                # 1. Créer le nouvel album
                nouvel_album = Album.objects.create(
                    utilisateur=request.user,
                    nom=nom_album
                )
                # 2. Lier la publication à cet album
                Enregistrement.objects.create(
                    utilisateur=request.user,
                    publication=post,
                    album=nouvel_album
                )
                messages.success(request, f"Album '{nom_album}' créé et publication enregistrée.")

        # Action 4 : Retirer des enregistrements (Unsave)
        elif action == "unsave":
            Enregistrement.objects.filter(
                utilisateur=request.user,
                publication=post
            ).delete()
            messages.info(request, "Publication retirée de vos enregistrements.")

    # Après l'action, on redirige l'utilisateur vers la même page
    return redirect("accueil")
