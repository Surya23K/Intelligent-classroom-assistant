import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_assignment_system.settings')
django.setup()

from django.contrib.auth.models import User
from administration.models import UserProfile

def create_student():
    username = "student_test"
    password = "password123"
    email = "student@example.com"

    if User.objects.filter(username=username).exists():
        print(f"User {username} already exists.")
        user = User.objects.get(username=username)
    else:
        user = User.objects.create_user(username=username, password=password, email=email)
        print(f"User {username} created.")

    # Get or create profile
    profile, created = UserProfile.objects.get_or_create(user=user)
    profile.role = "STUDENT"
    profile.save()
    print(f"Profile for {username} updated to role: STUDENT")

if __name__ == "__main__":
    create_student()
