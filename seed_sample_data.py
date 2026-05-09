import os
import django
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_assignment_system.settings')
django.setup()

from django.contrib.auth.models import User
from assignments.models import Assignment, Question, StudentSubmission, QuestionMark

def seed_data():
    # 1. Get or create a teacher
    teacher, created = User.objects.get_or_create(username='teacher_demo', is_staff=True)
    if created:
        teacher.set_password('pass123')
        teacher.save()
        print(f"Created teacher: teacher_demo / pass123")

    # 2. Create an Assignment
    assignment = Assignment.objects.create(
        user=teacher,
        title="Python Basics Quiz",
        part_name="Section A",
        description="A basic quiz on Python syntax and data types.",
        education_level="Undergraduate (UG)",
        difficulty="Easy",
        num_questions=3,
        marks_per_question=10
    )
    print(f"Created assignment: {assignment.title}")

    # 3. Create Questions
    q1 = Question.objects.create(assignment=assignment, text="What is the output of print(2**3)?")
    q2 = Question.objects.create(assignment=assignment, text="How do you define a function in Python?")
    q3 = Question.objects.create(assignment=assignment, text="What is a list comprehension?")
    print("Created 3 questions.")

    # 4. Create Student Submissions
    students = ["Alice Smith", "Bob Jones", "Charlie Brown"]
    answers = [
        "It outputs 8.",
        "Use the 'def' keyword followed by the function name.",
        "It is a concise way to create lists."
    ]

    for name in students:
        submission = StudentSubmission.objects.create(
            assignment=assignment,
            student_name=name,
            is_graded=False
        )
        # Create marks/answers
        for i, q in enumerate([q1, q2, q3]):
            ai_val = 10 * random.uniform(0.7, 0.95)
            QuestionMark.objects.create(
                submission=submission,
                question=q,
                student_answer=f"This is {name}'s answer to: {q.text}",
                ai_suggested_marks=round(ai_val, 1),
                actual_marks=round(ai_val, 1)
            )
        print(f"Created submission for {name}")

if __name__ == "__main__":
    seed_data()
    print("Sample data seeded successfully!")
