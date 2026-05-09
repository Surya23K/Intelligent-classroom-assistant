import os
import django
import sys

# Setup django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_assignment_system.settings')
django.setup()

from lectures.models import Lecture
from django.contrib.auth.models import User
from django.core.files.base import ContentFile

def verify_lecture_system():
    print("--- Verifying Lecture System ---")
    
    # 1. Check if User exists
    user = User.objects.first()
    if not user:
        print("Creating test user...")
        user = User.objects.create_user('testteacher', 'test@example.com', 'password123')
    
    # 2. Test Model Creation
    print("Testing Lecture model creation...")
    try:
        lecture = Lecture.objects.create(
            teacher=user,
            title="Verification Test Lecture",
            video=ContentFile(b"fake video content", name="test.mp4")
        )
        print(f"Successfully created lecture: {lecture.title}")
    except Exception as e:
        print(f"FAILED model creation: {e}")
        return

    # 3. Test Service (Mocking if needed, but let's see if we can just dry run imports)
    print("Checking AI services imports and initialization...")
    try:
        from lectures.services import LectureProcessor
        processor = LectureProcessor()
        print("LectureProcessor initialized successfully.")
    except Exception as e:
        print(f"FAILED service initialization: {e}")
    
    # Clean up test data if desired (optional)
    # lecture.delete()
    
    print("--- Verification Complete ---")

if __name__ == "__main__":
    verify_lecture_system()
