import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'vehicle_service_mgnt.settings')
django.setup()
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

def bootstrap_admin():
    username = os.environ.get('BOOTSTRAP_ADMIN_USERNAME', '').strip()
    password = os.environ.get('BOOTSTRAP_ADMIN_PASSWORD', '')
    if not username or not password:
        raise ValueError('Admin username and password are required')
    User = get_user_model()
    user = User.objects.filter(username=username).first()
    if user is not None and not user.is_superuser:
        raise ValueError('Refusing to modify an existing non-superuser')
    if user is None:
        user = User(username=username, is_staff=True, is_superuser=True, is_active=True)
    user.full_clean(exclude=['password'])
    validate_password(password, user)
    user.set_password(password)
    user.is_staff = True
    user.is_active = True
    user.save()

if __name__ == '__main__':
    bootstrap_admin()
