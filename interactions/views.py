import json
from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib.auth import get_user_model
from django.views.decorators.http import require_POST

from .models import Abonnement, Like, Notification, Album
from gallery.models import Publication
from gallery.models import Commentaire

User = get_user_model()


def _creer_notification(utilisateur, expediteur, type_, message, lien=''):
    """Helper: create a notif only when recipient != sender."""
    if utilisateur != expediteur:
        Notification.objects.create(
            utilisateur=utilisateur,
            expediteur=expediteur,
            type=type_,
            message=message,
            lien=lien,
        )


# ─── LIKES ────────────────────────────────────────────────────────────────────

@login_required(login_url='/login/')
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
            type_='like',
            message=f"{request.user.username} a aimé votre publication « {publication.titre} ».",
            lien=f"/publication/{publication.pk}/",
        )
    count = publication.likes.count()
    return JsonResponse({'liked': liked, 'count': count})


# ─── COMMENTS ─────────────────────────────────────────────────────────────────

@login_required(login_url='/login/')
@require_POST
def ajouter_commentaire(request, pk):
    publication = get_object_or_404(Publication, pk=pk)
    contenu = request.POST.get('contenu', '').strip()
    if contenu:
        commentaire = Commentaire.objects.create(
            utilisateur=request.user,
            publication=publication,
            contenu=contenu,
        )
        _creer_notification(
            utilisateur=publication.utilisateur,
            expediteur=request.user,
            type_='comment',
            message=f"{request.user.username} a commenté « {publication.titre} » : «\u00a0{contenu[:60]}\u00a0»",
            lien=f"/publication/{publication.pk}/",
        )
    return redirect('publication_detail', pk=pk)


@login_required(login_url='/login/')
@require_POST
def supprimer_commentaire(request, cid):
    commentaire = get_object_or_404(Commentaire, pk=cid)
    pk = commentaire.publication.pk
    if commentaire.utilisateur == request.user:
        commentaire.delete()
    return redirect('publication_detail', pk=pk)


# ─── FOLLOW ───────────────────────────────────────────────────────────────────

@login_required(login_url='/login/')
@require_POST
def toggle_follow(request, username):
    cible = get_object_or_404(User, username=username)
    if request.user == cible:
        return JsonResponse({'error': 'cannot follow self'}, status=400)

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
            type_='follow',
            message=f"{request.user.username} s'est abonné à votre profil.",
            lien=f"/profil/{request.user.username}/",
        )
    count = cible.mes_abonnes.count()
    return JsonResponse({'following': following, 'count': count})


# ─── ENREGISTRER (Save to Album) ──────────────────────────────────────────────

@login_required(login_url='/login/')
@require_POST
def enregistrer_publication(request, pk):
    """Save (or unsave) a publication to one of the user's albums."""
    publication = get_object_or_404(Publication, pk=pk)
    body = json.loads(request.body) if request.content_type == 'application/json' else request.POST
    album_id = body.get('album_id')

    if not album_id:
        return JsonResponse({'error': 'album_id requis'}, status=400)

    album = get_object_or_404(Album, pk=album_id, utilisateur=request.user)

    if publication in album.publications.all():
        album.publications.remove(publication)
        saved = False
    else:
        album.publications.add(publication)
        saved = True
        _creer_notification(
            utilisateur=publication.utilisateur,
            expediteur=request.user,
            type_='like',
            message=f"{request.user.username} a enregistré votre publication « {publication.titre} » dans « {album.nom} ».",
            lien=f"/publication/{publication.pk}/",
        )
    return JsonResponse({'saved': saved, 'album': album.nom})


@login_required(login_url='/login/')
@require_POST
def supprimer_de_album(request, pk):
    """Remove a publication from an album."""
    publication = get_object_or_404(Publication, pk=pk)
    body = json.loads(request.body) if request.content_type == 'application/json' else request.POST
    album_id = body.get('album_id')

    if not album_id:
        return JsonResponse({'error': 'album_id requis'}, status=400)

    album = get_object_or_404(Album, pk=album_id, utilisateur=request.user)
    album.publications.remove(publication)
    return JsonResponse({'removed': True, 'album': album.nom})


# ─── NOTIFICATIONS ────────────────────────────────────────────────────────────

@login_required(login_url='/login/')
def notifications_json(request):
    """AJAX endpoint: unread count + last 8 notifications."""
    notifs = Notification.objects.filter(utilisateur=request.user).select_related('expediteur')[:8]
    unread = Notification.objects.filter(utilisateur=request.user, est_lue=False).count()
    data = {
        'unread': unread,
        'notifications': [
            {
                'id': n.pk,
                'type': n.type,
                'message': n.message,
                'lien': n.lien,
                'est_lue': n.est_lue,
                'date': n.date_creation.strftime('%d/%m %H:%M'),
                'avatar': n.expediteur.username[0].upper() if n.expediteur else '?',
            }
            for n in notifs
        ],
    }
    return JsonResponse(data)


@login_required(login_url='/login/')
def marquer_notifications_lues(request):
    """Mark all notifications as read and redirect."""
    Notification.objects.filter(utilisateur=request.user, est_lue=False).update(est_lue=True)
    return redirect(request.META.get('HTTP_REFERER', '/'))
