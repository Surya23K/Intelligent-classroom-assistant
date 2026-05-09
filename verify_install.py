try:
    import pkg_resources
    print(f"pkg_resources version: {pkg_resources.__version__ if hasattr(pkg_resources, '__version__') else 'unknown'}")
except ImportError:
    print("pkg_resources NOT FOUND")

import django
import face_recognition
import cv2
import numpy as np

print(f"Django version: {django.get_version()}")
try:
    print(f"face_recognition version: {face_recognition.__version__}")
except Exception as e:
    print(f"face_recognition Import Error: {e}")

print(f"OpenCV version: {cv2.__version__}")
print(f"Numpy version: {np.__version__}")
print("Verification Success!")
