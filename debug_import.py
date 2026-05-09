import traceback
import sys
import os

sys.path.append(os.getcwd())

try:
    print("Attempting to import assignments.views...")
    from assignments import views
    print("Import successful!")
except ImportError:
    print("Caught expected ImportError:")
    traceback.print_exc()
except Exception:
    print("Caught unexpected exception:")
    traceback.print_exc()
