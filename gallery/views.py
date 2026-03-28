from django.shortcuts import render

from .models import Publication

def test_view(request):
    # Jbed aker tswira t-uploada-t
    tous_les_posts = Publication.objects.all().order_by('-date_creation')
    context = {
        'posts': tous_les_posts,
    }
    return render(request, 'gallery/index.html', context)
