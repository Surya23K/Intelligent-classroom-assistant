import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_assignment_system.settings')
django.setup()

from evaluations.models import PresentationEvaluation
from evaluations.utils import process_presentation

def check_evaluations():
    evals = PresentationEvaluation.objects.all().order_by('-created_at')
    if not evals.exists():
        print("No evaluations found.")
        return

    print(f"Found {evals.count()} evaluations.")
    for e in evals:
        status = "Analyzed" if e.transcript else "Pending Analysis"
        print(f"ID: {e.id} | Student: {e.student_name} | Subject: {e.subject} | Status: {status}")
        
        if not e.transcript:
            print(f"Triggering analysis for ID {e.id}...")
            try:
                process_presentation(e)
                print(f"SUCCESS: Analysis completed for ID {e.id}")
            except Exception as ex:
                print(f"FAILED: Error analyzing ID {e.id}: {str(ex)}")

if __name__ == "__main__":
    check_evaluations()
