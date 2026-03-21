from django.shortcuts import render

def test_view(request):
    # Ghadi nsifto wa7d l'couleur test (limounia maslan)
    # Had l'couleur hiya li ghat-appliquer f'l'Glow d l'index.html
    context = {
        'couleur': '#ff4757',
        'titre': 'Pinterest Clone Test'
    }
    return render(request, 'gallery/index.html', context)
