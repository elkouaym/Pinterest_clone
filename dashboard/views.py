import json
from datetime import timedelta
from django.utils import timezone
from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Count, Q
from django.db.models.functions import TruncDate
from django.contrib.auth import get_user_model

from .decorators import admin_required
from gallery.models import Publication, Tag, Album, Commentaire
from interactions.models import Like, Abonnement, Notification
from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib import messages

User = get_user_model()


@admin_required
def dashboard_home(request):
    # --- LOGIQUE DU GRAPHIQUE (AJAX) ---
    chart_days = int(request.GET.get('chart', 7)) # 7 jours par défaut, ou 30 si cliqué

    # Si la requête vient du JavaScript (Fetch AJAX)
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        labels = []
        data = []
        today = timezone.now().date()

        # On boucle sur les 'n' derniers jours pour remplir le graph
        for i in range(chart_days - 1, -1, -1):
            target_date = today - timedelta(days=i)
            # On compte le nombre de publications pour ce jour précis
            count = Publication.objects.filter(date_creation__date=target_date).count()

            labels.append(target_date.strftime('%d %b')) # Ex: "15 Mai"
            data.append(count)

        # On retourne uniquement les données JSON pour le Graphique
        return JsonResponse({'labels': labels, 'data': data})

    # --- RESTE DE TA FONCTION NORMALE ---
    """Main dashboard — KPI stats, charts, recent activity."""
    now = timezone.now()
    seven_days_ago = now - timedelta(days=7)
    thirty_days_ago = now - timedelta(days=30)

    # ── KPI: Users ──────────────────────────────────────────
    total_users = User.objects.count()
    new_users_week = User.objects.filter(date_joined__gte=seven_days_ago).count()
    new_users_prev_week = User.objects.filter(
        date_joined__gte=seven_days_ago - timedelta(days=7),
        date_joined__lt=seven_days_ago,
    ).count()
    users_growth = _calc_growth(new_users_week, new_users_prev_week)

    # ── KPI: Publications (Properties) ──────────────────────
    total_publications = Publication.objects.count()
    new_pubs_week = Publication.objects.filter(date_creation__gte=seven_days_ago).count()
    new_pubs_prev_week = Publication.objects.filter(
        date_creation__gte=seven_days_ago - timedelta(days=7),
        date_creation__lt=seven_days_ago,
    ).count()
    pubs_growth = _calc_growth(new_pubs_week, new_pubs_prev_week)

    # ── KPI: Engagement ─────────────────────────────────────
    total_likes = Like.objects.count()
    total_comments = Commentaire.objects.count()
    total_engagement = total_likes + total_comments
    eng_week = (
        Like.objects.filter(date_creation__gte=seven_days_ago).count()
        + Commentaire.objects.filter(date_creation__gte=seven_days_ago).count()
    )
    eng_prev_week = (
        Like.objects.filter(
            date_creation__gte=seven_days_ago - timedelta(days=7),
            date_creation__lt=seven_days_ago,
        ).count()
        + Commentaire.objects.filter(
            date_creation__gte=seven_days_ago - timedelta(days=7),
            date_creation__lt=seven_days_ago,
        ).count()
    )
    eng_growth = _calc_growth(eng_week, eng_prev_week)

    # ── KPI: Conversion (followers / total users %) ─────────
    total_follows = Abonnement.objects.count()
    conversion = round((total_follows / total_users * 100), 1) if total_users else 0
    follows_week = Abonnement.objects.filter(date_abonnement__gte=seven_days_ago).count()
    follows_prev_week = Abonnement.objects.filter(
        date_abonnement__gte=seven_days_ago - timedelta(days=7),
        date_abonnement__lt=seven_days_ago,
    ).count()
    conv_growth = _calc_growth(follows_week, follows_prev_week)

    # ── Chart: Publications per day (last 7 days) ───────────
    pubs_by_day = (
        Publication.objects
        .filter(date_creation__gte=seven_days_ago)
        .annotate(day=TruncDate('date_creation'))
        .values('day')
        .annotate(count=Count('id'))
        .order_by('day')
    )
    chart_labels = []
    chart_data = []
    for i in range(7):
        d = (now - timedelta(days=6 - i)).date()
        chart_labels.append(d.strftime('%d %b'))
        found = next((x for x in pubs_by_day if x['day'] == d), None)
        chart_data.append(found['count'] if found else 0)

    # ── Chart: Tag distribution (top 6 tags) ────────────────
    top_tags = (
        Tag.objects
        .annotate(pub_count=Count('publications'))
        .order_by('-pub_count')[:6]
    )
    tag_labels = [t.nom for t in top_tags]
    tag_data = [t.pub_count for t in top_tags]

    # ── Recent Activity (last 15 notifications) ─────────────
    recent_notifs = (
        Notification.objects
        .select_related('utilisateur', 'expediteur')
        .order_by('-date_creation')[:15]
    )

    # ── Top users by publications ───────────────────────────
    top_users = (
        User.objects
        .annotate(pub_count=Count('publications'))
        .order_by('-pub_count')[:5]
    )

    # ── Most liked publications ─────────────────────────────
    most_liked = (
        Publication.objects
        .annotate(like_count=Count('likes'))
        .order_by('-like_count')[:5]
    )

    # ── Total albums ────────────────────────────────────────
    total_albums = Album.objects.count()

    context = {
        # KPIs
        'total_users': total_users,
        'new_users_week': new_users_week,
        'users_growth': users_growth,
        'total_publications': total_publications,
        'new_pubs_week': new_pubs_week,
        'pubs_growth': pubs_growth,
        'total_engagement': total_engagement,
        'total_likes': total_likes,
        'total_comments': total_comments,
        'eng_growth': eng_growth,
        'conversion': conversion,
        'total_follows': total_follows,
        'conv_growth': conv_growth,
        'total_albums': total_albums,
        # Charts (serialised for JS)
        'chart_labels': json.dumps(chart_labels),
        'chart_data': json.dumps(chart_data),
        'tag_labels': json.dumps(tag_labels),
        'tag_data': json.dumps(tag_data),
        # Tables
        'recent_notifs': recent_notifs,
        'top_users': top_users,
        'most_liked': most_liked,
        'active_page': 'home',
    }
    return render(request, 'dashboard/index.html', context)


@admin_required
def dashboard_users(request):
    """User management list."""
    q = request.GET.get('q', '').strip()
    users = User.objects.annotate(
        pub_count=Count('publications'),
    ).order_by('-date_joined')
    if q:
        users = users.filter(
            Q(username__icontains=q) |
            Q(email__icontains=q) |
            Q(first_name__icontains=q) |
            Q(last_name__icontains=q)
        )
    return render(request, 'dashboard/users.html', {
        'users': users,
        'search_query': q,
        'total_users': User.objects.count(),
        'active_page': 'users',
    })


@admin_required
def dashboard_properties(request):
    """Publication management grid."""
    q = request.GET.get('q', '').strip()
    publications = (
        Publication.objects
        .select_related('utilisateur')
        .annotate(like_count=Count('likes'))
        .order_by('-date_creation')
    )
    if q:
        publications = publications.filter(
            Q(titre__icontains=q) |
            Q(description__icontains=q) |
            Q(utilisateur__username__icontains=q)
        )
    return render(request, 'dashboard/properties.html', {
        'publications': publications,
        'search_query': q,
        'total_publications': Publication.objects.count(),
        'active_page': 'properties',
    })


@admin_required
def dashboard_api_chart(request):
    """AJAX endpoint for dynamic chart data."""
    now = timezone.now()
    days = int(request.GET.get('days', 7))
    start = now - timedelta(days=days)

    pubs_by_day = (
        Publication.objects
        .filter(date_creation__gte=start)
        .annotate(day=TruncDate('date_creation'))
        .values('day')
        .annotate(count=Count('id'))
        .order_by('day')
    )
    labels = []
    data = []
    for i in range(days):
        d = (now - timedelta(days=days - 1 - i)).date()
        labels.append(d.strftime('%d %b'))
        found = next((x for x in pubs_by_day if x['day'] == d), None)
        data.append(found['count'] if found else 0)

    return JsonResponse({'labels': labels, 'data': data})


def _calc_growth(current, previous):
    """Calculate percentage growth between two periods."""
    if previous == 0:
        return 100 if current > 0 else 0
    return round(((current - previous) / previous) * 100, 1)


def promouvoir_user(request, user_id):
    # Sécurité : vérifier que l'utilisateur actuel est bien un Superuser
    if not request.user.is_superuser:
        messages.error(request, "Accès refusé.")
        return redirect('dashboard:users') # awla 'users' 3la 7sab kifach msmiha 3ndk

    # Njebdou l-utilisateur mn l-Base de données w n-reddouh Admin
    user = get_object_or_404(User, id=user_id)
    user.is_superuser = True
    user.is_staff = True
    user.save()

    messages.success(request, f"{user.username} est maintenant un Admin.")
    return redirect('dashboard:users')


def supprimer_user(request, user_id):
    if not request.user.is_superuser:
        messages.error(request, "Accès refusé.")
        return redirect('dashboard:users')

    user = get_object_or_404(User, id=user_id)

    # Sécurité : ma-t-qderch t-msse7 rask b-l-ghalat
    if user == request.user:
        messages.error(request, "Vous ne pouvez pas vous supprimer vous-même.")
    else:
        user.delete()
        messages.success(request, "L'utilisateur a été supprimé définitivement.")

    return redirect('dashboard:users')
