from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import get_user_model
from .models import Profil

User = get_user_model()


class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={})
    )
    avatar = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={'accept': 'image/*'})
    )
    bio = forms.CharField(
        required=False,
        max_length=500,
        widget=forms.Textarea(attrs={'rows': 3})
    )

    consentement = forms.BooleanField(
        required=True,
        error_messages={'required': "Vous devez avoir 16 ans ou plus et accepter les conditions d'utilisation et la politique de confidentialité."},
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'avatar', 'bio']
        widgets = {
            'username': forms.TextInput(attrs={}),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            profil, created = Profil.objects.get_or_create(utilisateur=user)
            if self.cleaned_data.get('avatar'):
                profil.avatar = self.cleaned_data['avatar']
            if self.cleaned_data.get('bio'):
                profil.bio = self.cleaned_data['bio']
            profil.save()
        return user


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={})
    )


class ProfilForm(forms.ModelForm):
    username = forms.CharField(
        max_length=150, 
        required=True,
        widget=forms.TextInput(attrs={'class': 'modal-input', 'placeholder': 'Nom d\'utilisateur'})
    )

    class Meta:
        model = Profil
        fields = ['avatar', 'couverture', 'bio']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4, 'class': 'modal-input'}),
            'avatar': forms.FileInput(attrs={'accept': 'image/*'}),
            'couverture': forms.FileInput(attrs={'accept': 'image/*'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.utilisateur:
            self.fields['username'].initial = self.instance.utilisateur.username

    def save(self, commit=True):
        profil = super().save(commit=False)
        new_username = self.cleaned_data.get('username')
        if new_username:
            profil.utilisateur.username = new_username
            if commit:
                profil.utilisateur.save()
        if commit:
            profil.save()
        return profil


