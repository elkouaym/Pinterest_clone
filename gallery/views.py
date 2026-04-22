from django.shortcuts import render
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from .forms import PublicationForm, AlbumForm
from .models import Publication, Album
from django.shortcuts import render, redirect, get_object_or_404

def test_view(request):
    tag_demande = request.GET.get('tag')
    recherche = request.GET.get('q')

    tous_les_posts = Publication.objects.all().order_by('-date_creation')

    # 1. Filtrage b'Tag
    if tag_demande:
        tous_les_posts = tous_les_posts.filter(tags__nom=tag_demande)

    # 2. Filtrage b'Recherche
    if recherche:
        tous_les_posts = tous_les_posts.filter(
            Q(titre__icontains=recherche) |          # Titre (icontains = majuscule/minuscule )
            Q(description__icontains=recherche) |    # Description
            Q(tags__nom__icontains=recherche) |      # tag
            Q(couleur_dominante__icontains=recherche) # AWLA f'l'Alwan
        ).distinct() # distinct() bach tswira ma-t-banch lik jouj mrat ila kan tag w titre fihom nefs l'kelma

    context = {
        'posts': tous_les_posts,
        'tag_actif': tag_demande,
        'recherche_active': recherche,
    }
    return render(request, 'gallery/index.html', context)

def publication_detail(request, pk):
    # Jbed tswira b'l'ID dyalha
    post = get_object_or_404(Publication, pk=pk)

    # Jbed ga3 les commentaires li m-rbotin b'had tswira (b'le plus récent)
    commentaires = post.commentaires.all().order_by('-date_creation')

    context = {
        'post': post,
        'commentaires': commentaires,
    }
    return render(request, 'gallery/detail.html', context)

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
        raise PermissionDenied("Vous n'avez pas le droit de modifier cette image!")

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
        raise PermissionDenied("Vous n'avez pas le droit de supprimer cette image!")

    if request.method == 'POST':
        post.delete()
        return redirect('/')

    return redirect('publication_detail', pk=post.pk)


# ========================
# VUES ALBUMS
# ========================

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
    return render(request, 'gallery/album_detail.html', {
        'album': album,
        'publications': publications,
    })


@login_required(login_url='/login/')
def modifier_album(request, pk):
    album = get_object_or_404(Album, pk=pk)
    if request.user != album.utilisateur:
        raise PermissionDenied("Vous n'avez pas le droit de modifier cet album!")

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
        raise PermissionDenied("Vous n'avez pas le droit de supprimer cet album!")

    if request.method == 'POST':
        owner_username = album.utilisateur.username
        album.delete()
        return redirect('profil', username=owner_username)

    return redirect('album_detail', pk=pk)
