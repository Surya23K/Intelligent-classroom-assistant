import cv2
import face_recognition
import os
import numpy as np
import datetime
import time

# --- Django Integration Setup (Mocked for standalone use) ---
# In a real Django project, you would import your models here:
# from malpractice_app.models import MalpracticeAlert

def save_alert(name, alert_type, frame):
    """
    Saves an alert to the database and prints a warning.
    """
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n[ALERT - {timestamp}] {alert_type} detected for student: {name}")
    
    # Save frame as evidence
    evidence_dir = "malpractice_alerts"
    if not os.path.exists(evidence_dir):
        os.makedirs(evidence_dir)
    
    filename = f"{evidence_dir}/{name}_{int(time.time())}.jpg"
    cv2.imwrite(filename, frame)
    
    # Mocking Django Model Creation:
    # MalpracticeAlert.objects.create(
    #     student_name=name,
    #     alert_type=alert_type,
    #     screenshot=filename
    # )

# --- Configuration for Object Detection (Mobile Phone) ---
# Using MobileNetSSD which is lightweight and common for OpenCV
PROTOTXT = "MobileNetSSD_deploy.prototxt"
MODEL = "MobileNetSSD_deploy.caffemodel"
CLASSES = ["background", "aeroplane", "bicycle", "bird", "boat",
           "bottle", "bus", "car", "cat", "chair", "cow", "diningtable",
           "dog", "horse", "motorbike", "person", "pottedplant", "sheep",
           "sofa", "train", "tvmonitor", "cell phone"] # 'cell phone' is often index 21 in some models, or we filter by label

# Load Object Detection Model
net = None
if os.path.exists(PROTOTXT) and os.path.exists(MODEL):
    net = cv2.dnn.readNetFromCaffe(PROTOTXT, MODEL)
    print("Object detection model loaded.")
else:
    print("Warning: MobileNetSSD files not found. Mobile phone detection will be disabled.")
    print("Please download 'MobileNetSSD_deploy.prototxt' and 'MobileNetSSD_deploy.caffemodel' to enable.")

# --- Load Known Faces ---
known_face_encodings = []
known_face_names = []
known_faces_dir = "surya"

if os.path.exists(known_faces_dir):
    for file_name in os.listdir(known_faces_dir):
        image_path = os.path.join(known_faces_dir, file_name)
        try:
            image = face_recognition.load_image_file(image_path)
            encodings = face_recognition.face_encodings(image)
            if encodings:
                known_face_encodings.append(encodings[0])
                known_face_names.append(os.path.splitext(file_name)[0])
        except Exception as e:
            print(f"Error loading {image_path}: {e}")
else:
    print(f"Directory '{known_faces_dir}' not found.")

# --- Execution ---
video_capture = cv2.VideoCapture(0)
last_alert_time = 0
ALERT_COOLDOWN = 5 # seconds between alerts to avoid spamming

print("Malpractice Detection System Started. Press 'q' to quit.")

while True:
    ret, frame = video_capture.read()
    if not ret:
        break

    h, w = frame.shape[:2]
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # 1. Face Recognition & Multi-face Detection
    face_locations = face_recognition.face_locations(rgb_frame)
    face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
    
    student_name = "Unknown"
    malpractice_detected = False
    malpractice_reasons = []

    # Check for Multiple Faces
    if len(face_locations) > 1:
        malpractice_detected = True
        malpractice_reasons.append("MULTIPLE_FACES")

    for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
        matches = face_recognition.compare_faces(known_face_encodings, face_encoding)
        if True in matches:
            match_index = matches.index(True)
            student_name = known_face_names[match_index]
        
        # Color coding for UI
        color = (0, 255, 0) if student_name != "Unknown" else (0, 0, 255)
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        cv2.putText(frame, student_name, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

    if student_name == "Unknown" and len(face_locations) > 0:
        malpractice_detected = True
        malpractice_reasons.append("UNKNOWN_FACE")

    # 2. Mobile Phone Detection
    if net:
        blob = cv2.dnn.blobFromImage(cv2.resize(frame, (300, 300)), 0.007843, (300, 300), 127.5)
        net.setInput(blob)
        detections = net.forward()

        for i in range(detections.shape[2]):
            confidence = detections[0, 0, i, 2]
            if confidence > 0.5:
                idx = int(detections[0, 0, i, 1])
                # Filter for 'cell phone'. In many MobileNetSSD models, 'person' is 15. 
                # Labels vary by model, we'll try to find 'cell phone' or generic electronics.
                # For this demo, let's assume we check index 15 (person) and others.
                # Real implementation should map index correctly.
                # If idx == 21 (common for cell phone in SSD):
                if idx == 15: # This identifies person. Check your specific model map.
                     continue
                
                # Mocking phone detection for this snippet
                label = CLASSES[idx] if idx < len(CLASSES) else "Object"
                if label == "cell phone":
                    malpractice_detected = True
                    malpractice_reasons.append("MOBILE_PHONE")
                    # Draw box for object
                    box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
                    (startX, startY, endX, endY) = box.astype("int")
                    cv2.rectangle(frame, (startX, startY), (endX, endY), (0, 0, 255), 2)
                    cv2.putText(frame, "MOBILE DETECTED", (startX, startY - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

    # 3. Handle Alerts
    if malpractice_detected:
        current_time = time.time()
        # Visual Warning to Teacher/Student
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 60), (0, 0, 255), -1)
        cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)
        warning_msg = " | ".join(malpractice_reasons)
        cv2.putText(frame, f"WARNING: {warning_msg}", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        if current_time - last_alert_time > ALERT_COOLDOWN:
            for reason in malpractice_reasons:
                save_alert(student_name, reason, frame)
            last_alert_time = current_time

    cv2.imshow("Exam Malpractice Detection System", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

video_capture.release()
cv2.destroyAllWindows()
