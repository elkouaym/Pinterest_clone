from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import get_user_model
from .models import Profil

User = get_user_model()


class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'placeholder': 'Votre adresse email'})
    )
    avatar = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={'accept': 'image/*'})
    )
    bio = forms.CharField(
        required=False,
        max_length=500,
        widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'Parlez-nous de vous...'})
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'avatar', 'bio']
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': "Nom d'utilisateur"}),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            # Création automatique du profil
            profil, created = Profil.objects.get_or_create(utilisateur=user)
            if self.cleaned_data.get('avatar'):
                profil.avatar = self.cleaned_data['avatar']
            if self.cleaned_data.get('bio'):
                profil.bio = self.cleaned_data['bio']
            profil.save()
        return user


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'placeholder': "Nom d'utilisateur"})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Mot de passe'})
    )


class ProfilForm(forms.ModelForm):
    class Meta:
        model = Profil
        fields = ['avatar', 'bio']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Parlez-nous de vous...'}),
            'avatar': forms.FileInput(attrs={'accept': 'image/*'}),
        }
