from django import forms
from .models import Album

_input_cls = 'w-full px-4 py-3 border-2 border-gray-200 rounded-xl text-sm focus:border-indigo-400 focus:outline-none transition-all bg-gray-50 focus:bg-white'

class AlbumForm(forms.ModelForm):
    class Meta:
        model = Album
        fields = ['nom', 'description', 'couverture']
        widgets = {
            'nom': forms.TextInput(attrs={
                'class': _input_cls,
                'placeholder': "Nom de l'album",
            }),
            'description': forms.Textarea(attrs={
                'class': _input_cls + ' resize-none',
                'rows': 3,
                'placeholder': 'Description optionnelle...',
            }),
            'couverture': forms.FileInput(attrs={
                'class': 'w-full border-2 border-dashed border-gray-300 rounded-xl px-4 py-3 text-sm cursor-pointer hover:border-indigo-400 transition-colors',
                'accept': 'image/*',
            }),
        }
