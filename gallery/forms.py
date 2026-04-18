from django import forms
from .models import Publication

class PublicationForm(forms.ModelForm):
    class Meta:
        model = Publication
        # L'Astuce: Ma-n-ziydouch 'tags' w 'couleur' 7it l'IA dyalna hiya li gha-t-kellef bihom!
        # Ma-n-ziydouch 'utilisateur' 7it gha-n-lesqouh f'views otomatikiya.
        fields = ['titre', 'description', 'image']

        # N-zidou chwiya dyal Tailwind l'khaanat bach i-bano zwinin
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'w-full bg-gray-100 rounded-xl py-3 px-4 focus:ring-2 focus:ring-indigo-500 outline-none', 'placeholder': 'Ajouter un titre...'}),
            'description': forms.Textarea(attrs={'class': 'w-full bg-gray-100 rounded-xl py-3 px-4 focus:ring-2 focus:ring-indigo-500 outline-none', 'rows': 3, 'placeholder': 'Dites-nous en plus sur cette photo...'}),
            'image': forms.FileInput(attrs={'class': 'w-full bg-gray-50 rounded-xl py-3 px-4 border border-dashed border-gray-300'}),
        }
