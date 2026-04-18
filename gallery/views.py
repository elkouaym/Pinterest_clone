from django.shortcuts import render
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from .forms import PublicationForm
from .models import Publication
from django.shortcuts import render,redirect,get_object_or_404
from .models import Publication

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

@login_required(login_url='/admin/login/') # L'daba n-khdmo b'login d'admin 7ta n-saybou login dyalna
def ajouter_publication(request):
    if request.method == 'POST':
        # request.FILES mohimma bzaf bach Django i-qra tswira
        form = PublicationForm(request.POST, request.FILES)

        if form.is_valid():
            # commit=False: Kat-goul l'Django tsna ma-t-sauvegardich f'DB 7ta n-zidou l'Utilisateur
            nouvelle_pub = form.save(commit=False)
            nouvelle_pub.utilisateur = request.user
            nouvelle_pub.save()
            # Mli kat-dir save() hna, l'IA dyal Imagga k-t-khdem w k-t-leseq les tags!

            form.save_m2m() # Bach Django ma-y-t-kherbe9ch f'relations
            nouvelle_pub.generer_tags_ia() # L-Fyi9a dyal l'IA!

            return redirect('/') # Rj3ou l'Accueil mn b3d ma i-sayeb l'post
    else:
        form = PublicationForm()

    return render(request, 'gallery/ajouter.html', {'form': form})

@login_required(login_url='/admin/login/')
def modifier_publication(request, pk):
    post = get_object_or_404(Publication, pk=pk)

    # SÉCURITÉ: Wach had l'utilisateur houwa moul tswira?
    if request.user != post.utilisateur:
        raise PermissionDenied("Ma-3ndkch l'7e9 t-beddel had tswira!")

    if request.method == 'POST':
        # instance=post kat-3ni: Beddel f'had l'post nite, ma-t-creyich wahed jdid
        form = PublicationForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            return redirect('publication_detail', pk=post.pk)
    else:
        form = PublicationForm(instance=post)

    return render(request, 'gallery/modifier.html', {'form': form, 'post': post})

@login_required(login_url='/admin/login/')
def supprimer_publication(request, pk):
    post = get_object_or_404(Publication, pk=pk)

    # SÉCURITÉ: Wach houwa moul tswira?
    if request.user != post.utilisateur:
        raise PermissionDenied("Ma-3ndkch l'7e9 t-messa7 had tswira!")

    if request.method == 'POST':
        post.delete() # L-Mssi7 d'bessa7
        return redirect('/') # Rj3ou l'Accueil

    return redirect('publication_detail', pk=post.pk)
