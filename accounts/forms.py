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
accounts/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from .forms import RegisterForm, LoginForm, ProfilForm
from .models import Profil

User = get_user_model()


def register_view(request):
    if request.user.is_authenticated:
        return redirect('accueil')

    if request.method == 'POST':
        form = RegisterForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Bienvenue {user.username} ! Votre compte a été créé.")
            return redirect('profil', username=user.username)
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('accueil')

    username_ok = None
    login_error = None

    if request.method == 'POST':
        username_saisi = request.POST.get('username', '').strip()
        password_saisi = request.POST.get('password', '')

        if not username_saisi:
            login_error = 'username_empty'
            username_ok = False
        elif not User.objects.filter(username=username_saisi).exists():
            login_error = 'username_not_found'
            username_ok = False
        else:
            username_ok = True
            user = authenticate(request, username=username_saisi, password=password_saisi)
            if user is not None:
                login(request, user)
                messages.success(request, f"Bon retour, {user.username} !")
                next_url = request.GET.get('next', 'accueil')
                return redirect(next_url)
            else:
                login_error = 'wrong_password'

        form = LoginForm(request, data=request.POST)
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {
        'form': form,
        'username_ok': username_ok,
        'login_error': login_error,
        'username_saisi': request.POST.get('username', '') if request.method == 'POST' else '',
    })


def logout_view(request):
    logout(request)
    messages.info(request, "Vous avez été déconnecté.")
    return redirect('login')


def profil_view(request, username):
    profil_user = get_object_or_404(User, username=username)
    profil, created = Profil.objects.get_or_create(utilisateur=profil_user)

    from gallery.models import Album, Publication

    albums = Album.objects.filter(utilisateur=profil_user).order_by('-date_creation')
    publications_sans_album = Publication.objects.filter(
        utilisateur=profil_user, album__isnull=True
    ).order_by('-date_creation')
    total_publications = Publication.objects.filter(utilisateur=profil_user).count()

    if request.method == 'POST' and request.user == profil_user:
        profil_form = ProfilForm(request.POST, request.FILES, instance=profil)
        if profil_form.is_valid():
            profil_form.save()
            messages.success(request, "Profil mis à jour avec succès !")
            return redirect('profil', username=username)
    else:
        profil_form = ProfilForm(instance=profil)

    return render(request, 'accounts/profil.html', {
        'profil_user': profil_user,
        'profil': profil,
        'albums': albums,
        'publications_sans_album': publications_sans_album,
        'total_publications': total_publications,
        'profil_form': profil_form,
        'is_owner': request.user == profil_user,
    })