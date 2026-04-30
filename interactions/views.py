import json

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

from gallery.models import Album, Commentaire, Enregistrement, Publication

from .models import Abonnement, Like, Notification

User = get_user_model()


def _creer_notification(utilisateur, expediteur, type_, message, lien=""):
    if utilisateur != expediteur:
        Notification.objects.create(
            utilisateur=utilisateur,
            expediteur=expediteur,
            type=type_,
            message=message,
            lien=lien,
        )


@login_required(login_url="/login/")
@require_POST
def toggle_like(request, pk):
    publication = get_object_or_404(Publication, pk=pk)
    like, created = Like.objects.get_or_create(
        utilisateur=request.user,
        publication=publication,
    )
    if not created:
        like.delete()
        liked = False
    else:
        liked = True
        _creer_notification(
            utilisateur=publication.utilisateur,
            expediteur=request.user,
            type_="like",
            message=f"{request.user.username} a aime votre publication \"{publication.titre}\".",
            lien=f"/publication/{publication.pk}/",
        )
    count = publication.likes.count()
    return JsonResponse({"liked": liked, "count": count})


@login_required(login_url="/login/")
@require_POST
def ajouter_commentaire(request, pk):
    publication = get_object_or_404(Publication, pk=pk)
    contenu = request.POST.get("contenu", "").strip()
    if contenu:
        # 1. N-cheddou l'commentaire f' variable
        nouveau_commentaire = Commentaire.objects.create(
            utilisateur=request.user,
            publication=publication,
            contenu=contenu,
        )

        # 2. N-zidou l'ID dyal l'commentaire f' l'URL (lien)
        _creer_notification(
            utilisateur=publication.utilisateur,
            expediteur=request.user,
            type_="comment",
            message=f"{request.user.username} a commente \"{publication.titre}\" : \"{contenu[:60]}\"",
            lien=f"/publication/{publication.pk}/#comment-{nouveau_commentaire.pk}", # <-- Hna zedna l'Anchor
        )
    return redirect("publication_detail", pk=pk)


@login_required(login_url="/login/")
@require_POST
def supprimer_commentaire(request, cid):
    commentaire = get_object_or_404(Commentaire, pk=cid)
    pk = commentaire.publication.pk
    if commentaire.utilisateur == request.user:
        commentaire.delete()
    return redirect("publication_detail", pk=pk)


@login_required(login_url="/login/")
@require_POST
def toggle_follow(request, username):
    cible = get_object_or_404(User, username=username)
    if request.user == cible:
        return JsonResponse({"error": "cannot follow self"}, status=400)

    abonnement, created = Abonnement.objects.get_or_create(
        suiveur=request.user,
        suivi=cible,
    )
    if not created:
        abonnement.delete()
        following = False
    else:
        following = True
        _creer_notification(
            utilisateur=cible,
            expediteur=request.user,
            type_="follow",
            message=f"{request.user.username} s'est abonne a votre profil.",
            lien=f"/profil/{request.user.username}/",
        )
    count = cible.mes_abonnes.count()
    return JsonResponse({"following": following, "count": count})


@login_required(login_url="/login/")
@require_POST
def enregistrer_publication(request, pk):
    publication = get_object_or_404(Publication, pk=pk)

    is_json = request.content_type == "application/json"
    body = json.loads(request.body) if is_json else request.POST
    action = body.get("save_action")

    # Form mode from detail modal: explicit save actions (no toggle).
    if not is_json and action:
        if action == "remove":
            deleted_count, _ = Enregistrement.objects.filter(
                utilisateur=request.user,
                publication=publication,
            ).delete()
            if deleted_count:
                messages.success(request, "Publication retiree de vos enregistrements.")
            else:
                messages.info(request, "Cette publication n'etait pas enregistree.")
            return redirect("publication_detail", pk=publication.pk)

        if action == "simple":
            _, created = Enregistrement.objects.get_or_create(
                utilisateur=request.user,
                publication=publication,
                album=None,
            )
            if created:
                _creer_notification(
                    utilisateur=publication.utilisateur,
                    expediteur=request.user,
                    type_="like",
                    message=f"{request.user.username} a enregistre votre publication \"{publication.titre}\".",
                    lien=f"/publication/{publication.pk}/",
                )
                messages.success(request, "Publication enregistree dans votre profil.")
            else:
                messages.info(request, "Cette publication est deja enregistree dans votre profil.")

        elif action == "album":
            album = get_object_or_404(
                Album,
                pk=body.get("album_id"),
                utilisateur=request.user,
            )
            _, created = Enregistrement.objects.get_or_create(
                utilisateur=request.user,
                publication=publication,
                album=album,
            )
            if created:
                _creer_notification(
                    utilisateur=publication.utilisateur,
                    expediteur=request.user,
                    type_="like",
                    message=f"{request.user.username} a enregistre votre publication \"{publication.titre}\".",
                    lien=f"/publication/{publication.pk}/",
                )
            messages.success(request, f"Publication enregistree dans l'album \"{album.nom}\".")

        elif action == "new_album":
            nom_nouvel_album = body.get("nouveau_album", "").strip()
            if not nom_nouvel_album:
                messages.error(request, "Le nom du nouvel album est obligatoire.")
                return redirect("publication_detail", pk=publication.pk)

            album = Album.objects.create(
                utilisateur=request.user,
                nom=nom_nouvel_album,
                description="",
            )
            Enregistrement.objects.get_or_create(
                utilisateur=request.user,
                publication=publication,
                album=album,
            )
            _creer_notification(
                utilisateur=publication.utilisateur,
                expediteur=request.user,
                type_="like",
                message=f"{request.user.username} a enregistre votre publication \"{publication.titre}\".",
                lien=f"/publication/{publication.pk}/",
            )
            messages.success(request, f"Album \"{album.nom}\" cree et publication enregistree.")

        return redirect("publication_detail", pk=publication.pk)

    # AJAX mode used by existing feed/detail JS: keep toggle behavior.
    album_id = body.get("album_id")
    album = None
    if album_id:
        album = get_object_or_404(Album, pk=album_id, utilisateur=request.user)

    enregistrement, created = Enregistrement.objects.get_or_create(
        utilisateur=request.user,
        publication=publication,
        album=album,
    )

    if not created:
        enregistrement.delete()
        saved = False
    else:
        saved = True
        _creer_notification(
            utilisateur=publication.utilisateur,
            expediteur=request.user,
            type_="like",
            message=f"{request.user.username} a enregistre votre publication \"{publication.titre}\".",
            lien=f"/publication/{publication.pk}/",
        )

    return JsonResponse({"saved": saved, "album": album.nom if album else None})


@login_required(login_url="/login/")
@require_POST
def supprimer_de_album(request, pk):
    publication = get_object_or_404(Publication, pk=pk)
    Enregistrement.objects.filter(utilisateur=request.user, publication=publication).delete()
    return JsonResponse({"removed": True})


@login_required(login_url="/login/")
def notifications_json(request):
    notifs = (
        Notification.objects.filter(utilisateur=request.user, est_lue=False)
        .select_related("expediteur")
        .order_by("-date_creation")[:15]
    )
    unread = notifs.count()
    data = {
        "unread": unread,
        "notifications": [
            {
                "id": n.pk,
                "type": n.type,
                "message": n.message,
                "lien": n.lien,
                "est_lue": n.est_lue,
                "date": n.date_creation.strftime("%d/%m %H:%M"),
                "avatar": n.expediteur.username[0].upper() if n.expediteur else "?",
            }
            for n in notifs
        ],
    }
    return JsonResponse(data)


@login_required(login_url="/login/")
def marquer_notifications_lues(request):
    Notification.objects.filter(utilisateur=request.user, est_lue=False).update(est_lue=True)
    return redirect(request.META.get("HTTP_REFERER", "/"))


@login_required(login_url="/login/")
def marquer_une_notification_lue(request, pk):
    notification = get_object_or_404(Notification, pk=pk, utilisateur=request.user)
    notification.est_lue = True
    notification.save()

    if request.headers.get("x-requested-with") == "XMLHttpRequest" or request.GET.get("ajax"):
        return JsonResponse(
            {
                "status": "ok",
                "unread_count": request.user.notifications.filter(est_lue=False).count(),
            }
        )

    if notification.lien:
        return redirect(notification.lien)
    return redirect("accueil")
