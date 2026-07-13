import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'securenet.settings')
django.setup()

from user.models import CustomUser

def create_admin():
    username = 'Admin'
    password = 'Admin123'
    email = 'admin@securenet.com'

    user, created = CustomUser.objects.get_or_create(
        username=username,
        defaults={'email': email, 'is_staff': True, 'is_superuser': True}
    )

    if created:
        user.set_password(password)
        user.save()
        print(f"User '{username}' created successfully.")
    else:
        # Update existing user's password to match requirement
        user.set_password(password)
        user.is_staff = True
        user.is_superuser = True
        user.save()
        print(f"User '{username}' already exists. Password updated to '{password}'.")

if __name__ == '__main__':
    create_admin()
