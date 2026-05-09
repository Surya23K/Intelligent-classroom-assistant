import os
import django
import sys

# Setup django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_assignment_system.settings')
django.setup()

from django.contrib.auth.models import User

def create_user():
    username = 'teacher1'
    email = 'teacher1@example.com'
    password = 'password123'
    
    if not User.objects.filter(username=username).exists():
        User.objects.create_user(username, email, password)
        print(f"User '{username}' created successfully with password '{password}'")
    else:
        user = User.objects.get(username=username)
        user.set_password(password)
        user.save()
        print(f"User '{username}' already exists. Password reset to '{password}'")

if __name__ == "__main__":
    create_user()
