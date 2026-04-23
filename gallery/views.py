from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from .forms import PublicationForm, AlbumForm
from .models import Publication, Album


def test_view(request):
    tag_demande = request.GET.get('tag')
    recherche = request.GET.get('q')
    tous_les_posts = Publication.objects.all().order_by('-date_creation')

    if tag_demande:
        tous_les_posts = tous_les_posts.filter(tags__nom=tag_demande)

    if recherche:
        tous_les_posts = tous_les_posts.filter(
            Q(titre__icontains=recherche) |
            Q(description__icontains=recherche) |
            Q(tags__nom__icontains=recherche) |
            Q(couleur_dominante__icontains=recherche)
        ).distinct()

    return render(request, 'gallery/index.html', {
        'posts': tous_les_posts,
        'tag_actif': tag_demande,
        'recherche_active': recherche,
    })


def publication_detail(request, pk):
    post = get_object_or_404(Publication, pk=pk)
    commentaires = post.commentaires.all().order_by('date_creation')
    nb_likes = post.likes.count()
    user_a_like = (
        request.user.is_authenticated and
        post.likes.filter(utilisateur=request.user).exists()
    )
    # Follow state for the post author
    from interactions.models import Abonnement
    je_suis = (
        request.user.is_authenticated and
        request.user != post.utilisateur and
        Abonnement.objects.filter(suiveur=request.user, suivi=post.utilisateur).exists()
    )
    return render(request, 'gallery/detail.html', {
        'post': post,
        'commentaires': commentaires,
        'nb_likes': nb_likes,
        'user_a_like': user_a_like,
        'je_suis': je_suis,
    })


@login_required(login_url='/login/')
def ajouter_publication(request):
    if request.method == 'POST':
        form = PublicationForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            nouvelle_pub = form.save(commit=False)
            nouvelle_pub.utilisateur = request.user
            nouvelle_pub.save()
            form.save_m2m()
            nouvelle_pub.generer_tags_ia()
            return redirect('accueil')
    else:
        form = PublicationForm(user=request.user)
    return render(request, 'gallery/ajouter.html', {'form': form})


@login_required(login_url='/login/')
def modifier_publication(request, pk):
    post = get_object_or_404(Publication, pk=pk)
    if request.user != post.utilisateur:
        raise PermissionDenied()
    if request.method == 'POST':
        form = PublicationForm(request.POST, request.FILES, instance=post, user=request.user)
        if form.is_valid():
            form.save()
            return redirect('publication_detail', pk=post.pk)
    else:
        form = PublicationForm(instance=post, user=request.user)
    return render(request, 'gallery/modifier.html', {'form': form, 'post': post})


@login_required(login_url='/login/')
def supprimer_publication(request, pk):
    post = get_object_or_404(Publication, pk=pk)
    if request.user != post.utilisateur:
        raise PermissionDenied()
    if request.method == 'POST':
        post.delete()
        return redirect('accueil')
    return redirect('publication_detail', pk=post.pk)


@login_required(login_url='/login/')
def creer_album(request):
    if request.method == 'POST':
        form = AlbumForm(request.POST, request.FILES)
        if form.is_valid():
            album = form.save(commit=False)
            album.utilisateur = request.user
            album.save()
            return redirect('album_detail', pk=album.pk)
    else:
        form = AlbumForm()
    return render(request, 'gallery/creer_album.html', {'form': form})


def album_detail(request, pk):
    album = get_object_or_404(Album, pk=pk)
    publications = album.publications.all().order_by('-date_creation')
    return render(request, 'gallery/album_detail.html', {'album': album, 'publications': publications})


@login_required(login_url='/login/')
def modifier_album(request, pk):
    album = get_object_or_404(Album, pk=pk)
    if request.user != album.utilisateur:
        raise PermissionDenied()
    if request.method == 'POST':
        form = AlbumForm(request.POST, request.FILES, instance=album)
        if form.is_valid():
            form.save()
            return redirect('album_detail', pk=album.pk)
    else:
        form = AlbumForm(instance=album)
    return render(request, 'gallery/creer_album.html', {'form': form, 'album': album})


@login_required(login_url='/login/')
def supprimer_album(request, pk):
    album = get_object_or_404(Album, pk=pk)
    if request.user != album.utilisateur:
        raise PermissionDenied()
    if request.method == 'POST':
        owner_username = album.utilisateur.username
        album.delete()
        return redirect('profil', username=owner_username)
    return redirect('album_detail', pk=pk)
