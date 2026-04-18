"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
# 1. Zidna publication_detail f'l'import hna
from gallery.views import test_view, publication_detail
from django.conf import settings
from django.conf.urls.static import static
from gallery.views import test_view, publication_detail, ajouter_publication,modifier_publication, supprimer_publication

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', test_view, name='accueil'),

    # 2. Dkhelna l'lien jdid wast l'list, w 7iydna dik 'views.' 7it importinaha b'smiytha
    path('publication/<int:pk>/', publication_detail, name='publication_detail'),
    path('ajouter/', ajouter_publication, name='ajouter_publication'),
    path('publication/<int:pk>/modifier/', modifier_publication, name='modifier_publication'),
    path('publication/<int:pk>/supprimer/', supprimer_publication, name='supprimer_publication'),

]

# 3. Hadchi dyal tsawer kiy-bqa dima houwa l'lekher gaa3 f'l'fichier
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
