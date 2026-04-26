import json
from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib.auth import get_user_model
from django.views.decorators.http import require_POST

from .models import Abonnement, Like, Notification
from gallery.models import Publication, Album, Enregistrement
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
    
    # On supporte JSON ou POST classique
    if request.content_type == 'application/json':
        body = json.loads(request.body)
    else:
        body = request.POST
        
    album_id = body.get('album_id')
    album = None
    if album_id:
        album = get_object_or_404(Album, pk=album_id, utilisateur=request.user)

    # Now we check for the specific user/pub/album combo
    enregistrement, created = Enregistrement.objects.get_or_create(
        utilisateur=request.user,
        publication=publication,
        album=album
    )

    if not created:
        # S'il existe deja, on le supprime (Unsave)
        enregistrement.delete()
        saved = False
    else:
        # Nouveau enregistrement (Save)
        saved = True
        _creer_notification(
            utilisateur=publication.utilisateur,
            expediteur=request.user,
            type_='like',
            message=f"{request.user.username} a enregistré votre publication « {publication.titre} ».",
            lien=f"/publication/{publication.pk}/",
        )

    return JsonResponse({'saved': saved, 'album': album.nom})


@login_required(login_url='/login/')
@require_POST
def supprimer_de_album(request, pk):
    """Remove a publication from an album (via Enregistrement)."""
    publication = get_object_or_404(Publication, pk=pk)
    
    # Supprimer l'enregistrement correspondant
    Enregistrement.objects.filter(utilisateur=request.user, publication=publication).delete()
    
    return JsonResponse({'removed': True})


# ─── NOTIFICATIONS ────────────────────────────────────────────────────────────

@login_required(login_url='/login/')
def notifications_json(request):
    """AJAX endpoint: only unread notifications (limit 15)."""
    # On ne renvoie QUE les notifications non lues comme demandé ("supprimer de la liste")
    notifs = Notification.objects.filter(utilisateur=request.user, est_lue=False).select_related('expediteur').order_by('-date_creation')[:15]
    unread = notifs.count()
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


@login_required(login_url='/login/')
def marquer_une_notification_lue(request, pk):
    """Mark a single notification as read and redirect or return JSON."""
    notification = get_object_or_404(Notification, pk=pk, utilisateur=request.user)
    notification.est_lue = True
    notification.save()
    
    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('ajax'):
        return JsonResponse({'status': 'ok', 'unread_count': request.user.notifications.filter(est_lue=False).count()})

    if notification.lien:
        return redirect(notification.lien)
    return redirect('accueil')
