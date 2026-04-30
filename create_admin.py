import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
User = get_user_model()

if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@antigravity.io', 'admin123')
    print("Superuser créé avec succès !")
    print("Login: admin")
    print("Password: admin123")
else:
    print("L'utilisateur 'admin' existe déjà.")
    # Reset password just in case
    user = User.objects.get(username='admin')
    user.set_password('admin123')
    user.is_staff = True
    user.is_superuser = True
    user.save()
    print("Mot de passe réinitialisé pour l'utilisateur 'admin'.")
    print("Login: admin")
    print("Password: admin123")
