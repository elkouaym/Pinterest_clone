from django import forms
from .models import Publication, Album

class PublicationForm(forms.ModelForm):
    class Meta:
        model = Publication
        fields = ['titre', 'description', 'image', 'album']

        widgets = {
            'titre': forms.TextInput(attrs={'class': 'w-full bg-gray-100 rounded-xl py-3 px-4 focus:ring-2 focus:ring-indigo-500 outline-none', 'placeholder': 'Ajouter un titre...'}),
            'description': forms.Textarea(attrs={'class': 'w-full bg-gray-100 rounded-xl py-3 px-4 focus:ring-2 focus:ring-indigo-500 outline-none', 'rows': 3, 'placeholder': 'Dites-nous en plus sur cette photo...'}),
            'image': forms.FileInput(attrs={'class': 'w-full bg-gray-50 rounded-xl py-3 px-4 border border-dashed border-gray-300'}),
            'album': forms.Select(attrs={'class': 'w-full bg-gray-100 rounded-xl py-3 px-4 focus:ring-2 focus:ring-indigo-500 outline-none'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['album'].queryset = Album.objects.filter(utilisateur=user)
        self.fields['album'].required = False
        self.fields['album'].empty_label = "— Aucun album —"


class AlbumForm(forms.ModelForm):
    class Meta:
        model = Album
        fields = ['nom', 'description', 'couverture']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'w-full bg-gray-100 rounded-xl py-3 px-4 focus:ring-2 focus:ring-indigo-500 outline-none', 'placeholder': "Nom de l'album..."}),
            'description': forms.Textarea(attrs={'class': 'w-full bg-gray-100 rounded-xl py-3 px-4 focus:ring-2 focus:ring-indigo-500 outline-none', 'rows': 3, 'placeholder': 'Description de votre album...'}),
            'couverture': forms.FileInput(attrs={'class': 'w-full bg-gray-50 rounded-xl py-3 px-4 border border-dashed border-gray-300', 'accept': 'image/*'}),
        }
