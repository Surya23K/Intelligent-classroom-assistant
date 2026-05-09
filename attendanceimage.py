# import cv2
# import face_recognition
# import os
# import numpy as np
# import datetime
# import time

# def eye_aspect_ratio(eye):
#     # Compute the euclidean distances between the two sets of
#     # vertical eye landmarks (x, y)-coordinates
#     A = np.linalg.norm(np.array(eye[1]) - np.array(eye[5]))
#     B = np.linalg.norm(np.array(eye[2]) - np.array(eye[4]))

#     # Compute the euclidean distance between the horizontal
#     # eye landmark (x, y)-coordinates
#     C = np.linalg.norm(np.array(eye[0]) - np.array(eye[3]))

#     # Compute the eye aspect ratio
#     ear = (A + B) / (2.0 * C)

#     return ear

# def log_attendance(name, in_time, out_time):
#     filename = "attendance.csv"
#     if not os.path.exists(filename):
#         with open(filename, "w") as f:
#             f.write("Name,Date,In Time,Out Time\n")
    
#     date_str = in_time.strftime("%Y-%m-%d")
#     in_time_str = in_time.strftime("%H:%M:%S")
#     out_time_str = out_time.strftime("%H:%M:%S")
    
#     with open(filename, "a") as f:
#         f.write(f"{name},{date_str},{in_time_str},{out_time_str}\n")
#     print(f"Logged: {name} | In: {in_time_str} | Out: {out_time_str}")

# # Load known faces
# known_face_encodings = []
# known_face_names = []

# known_faces_dir = r"C:\Users\surya\OneDrive\Desktop\datasets\surya"

# if os.path.exists(known_faces_dir):
#     for file_name in os.listdir(known_faces_dir):
#         image_path = os.path.join(known_faces_dir, file_name)
#         try:
#             image = face_recognition.load_image_file(image_path)
#             encodings = face_recognition.face_encodings(image)
#             if len(encodings) > 0:
#                 encoding = encodings[0]
#                 known_face_encodings.append(encoding)
#                 known_face_names.append(os.path.splitext(file_name)[0])
#             else:
#                 print(f"No face found in {image_path}")
#         except Exception as e:
#             print(f"Error loading {image_path}: {e}")
# else:
#     print(f"Directory {known_faces_dir} not found.")

# print("Known faces loaded:", known_face_names)

# # Constants for Blink Detection
# EYE_AR_THRESH = 0.25  # Threshold below which eye is considered closed
# EYE_AR_CONSEC_FRAMES = 3  # consecutive frames for a blink

# # Variables for Blink Detection
# COUNTER = 0
# TOTAL_BLINKS = 0
# IS_REAL = False

# # Attendance Variables
# active_sessions = {} # {name: {'in_time': datetime, 'last_seen': datetime}}
# TIMEOUT_SECONDS = 5

# # Start webcam
# video_capture = cv2.VideoCapture(0)

# print("Starting video stream...")
# while True:
#     ret, frame = video_capture.read()
#     if not ret:
#         break

#     # Convert BGR to RGB
#     rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

#     # Detect faces and landmarks
#     face_locations = face_recognition.face_locations(rgb_frame)
#     face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
#     face_landmarks_list = face_recognition.face_landmarks(rgb_frame, face_locations)

#     current_verified_users = []

#     for (top, right, bottom, left), face_encoding, face_landmarks in zip(face_locations, face_encodings, face_landmarks_list):
        
#         # --- Liveness Detection Logic ---
#         left_eye = face_landmarks['left_eye']
#         right_eye = face_landmarks['right_eye']

#         leftEAR = eye_aspect_ratio(left_eye)
#         rightEAR = eye_aspect_ratio(right_eye)

#         # Average the EAR together for both eyes
#         ear = (leftEAR + rightEAR) / 2.0

#         if ear < EYE_AR_THRESH:
#             COUNTER += 1
#         else:
#             # If the eyes were closed for a sufficient number of
#             # then increment the total number of blinks
#             if COUNTER >= EYE_AR_CONSEC_FRAMES:
#                 TOTAL_BLINKS += 1
#                 IS_REAL = True # Liveness confirmed
#                 print("Blink Detected! Liveness Confirmed.")
            
#             # Reset the eye frame counter
#             COUNTER = 0

#         # --- Recognition Logic ---
#         matches = face_recognition.compare_faces(known_face_encodings, face_encoding)
#         name = "Unknown"

#         if True in matches:
#             match_index = matches.index(True)
#             name = known_face_names[match_index]

#         # Draw rectangle
#         color = (0, 0, 255) # Red for Unknown/Not Verified
#         if name != "Unknown":
#              if IS_REAL:
#                  color = (0, 255, 0) # Green for Verified Real Person
#                  label = f"{name} (Verified)"
#                  current_verified_users.append(name)
#              else:
#                  color = (0, 255, 255) # Yellow for Unverified (Needs Blink)
#                  label = f"{name} (Blink to Verify)"
#         else:
#             label = "Unknown"

#         cv2.rectangle(frame, (left, top), (right, bottom), color, 2)

#         # Display name and blink info
#         cv2.putText(frame, label, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)
        
#         # Display blink count on screen
#         cv2.putText(frame, f"Blinks: {TOTAL_BLINKS}", (10, 30),
#             cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
#         if not IS_REAL and name != "Unknown":
#              cv2.putText(frame, "PLEASE BLINK", (10, 60),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

#     # --- Attendance Logic ---
#     now = datetime.datetime.now()
    
#     # Update active sessions for currently verified users
#     for user in current_verified_users:
#         if user not in active_sessions:
#             active_sessions[user] = {'in_time': now, 'last_seen': now}
#             print(f"Session started for {user} at {now.strftime('%H:%M:%S')}")
#         else:
#             active_sessions[user]['last_seen'] = now

#     # Check for timeouts (User left)
#     users_to_remove = []
#     for user, data in active_sessions.items():
#         time_since_last_seen = (now - data['last_seen']).total_seconds()
#         if time_since_last_seen > TIMEOUT_SECONDS:
#             # User has been gone for > 5 seconds, mark them out
#             log_attendance(user, data['in_time'], data['last_seen'])
#             users_to_remove.append(user)
    
#     for user in users_to_remove:
#         del active_sessions[user]


#     cv2.imshow("Face Recognition Liveness Check", frame)

#     if cv2.waitKey(1) & 0xFF == ord("q"):
#         break

# video_capture.release()
# cv2.destroyAllWindows()


import cv2
import face_recognition
import os
import numpy as np
import datetime

# -------------------------------
# Eye Aspect Ratio Function
# -------------------------------
def eye_aspect_ratio(eye):
    A = np.linalg.norm(np.array(eye[1]) - np.array(eye[5]))
    B = np.linalg.norm(np.array(eye[2]) - np.array(eye[4]))
    C = np.linalg.norm(np.array(eye[0]) - np.array(eye[3]))
    ear = (A + B) / (2.0 * C)
    return ear

# -------------------------------
# Attendance Logging
# -------------------------------
def log_attendance(name, in_time, out_time):
    filename = "attendance.csv"

    if not os.path.exists(filename):
        with open(filename, "w") as f:
            f.write("Name,Date,In Time,Out Time\n")

    date_str = in_time.strftime("%Y-%m-%d")
    in_time_str = in_time.strftime("%H:%M:%S")
    out_time_str = out_time.strftime("%H:%M:%S")

    with open(filename, "a") as f:
        f.write(f"{name},{date_str},{in_time_str},{out_time_str}\n")

    print(f"Logged: {name} | In: {in_time_str} | Out: {out_time_str}")

# -------------------------------
# Load Known Faces
# -------------------------------
known_face_encodings = []
known_face_names = []

known_faces_dir = r"C:\Users\surya\OneDrive\Desktop\datasets\surya"

if os.path.exists(known_faces_dir):
    for file_name in os.listdir(known_faces_dir):
        image_path = os.path.join(known_faces_dir, file_name)
        try:
            image = face_recognition.load_image_file(image_path)
            encodings = face_recognition.face_encodings(image)
            if len(encodings) > 0:
                known_face_encodings.append(encodings[0])
                known_face_names.append(os.path.splitext(file_name)[0])
            else:
                print(f"No face found in {image_path}")
        except Exception as e:
            print(f"Error loading {image_path}: {e}")
else:
    print("Known faces directory not found.")

print("Loaded faces:", known_face_names)

# -------------------------------
# Constants
# -------------------------------
EYE_AR_THRESH = 0.21
EYE_AR_CONSEC_FRAMES = 3
TIMEOUT_SECONDS = 8

# -------------------------------
# Per-Person Tracking
# -------------------------------
liveness_data = {}  
# {name: {'counter':0, 'blinks':0, 'is_real':False}}

active_sessions = {}
# {name: {'in_time': datetime, 'last_seen': datetime}}

# -------------------------------
# Start Webcam
# -------------------------------
video_capture = cv2.VideoCapture(0)
print("Starting video stream...")

while True:
    ret, frame = video_capture.read()
    if not ret:
        break

    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    face_locations = face_recognition.face_locations(rgb_frame)
    face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
    face_landmarks_list = face_recognition.face_landmarks(rgb_frame, face_locations)

    current_verified_users = []
    now = datetime.datetime.now()

    for (top, right, bottom, left), face_encoding, face_landmarks in zip(
        face_locations, face_encodings, face_landmarks_list
    ):

        # -------------------------------
        # Face Recognition (Improved)
        # -------------------------------
        name = "Unknown"

        if len(known_face_encodings) > 0:
            face_distances = face_recognition.face_distance(
                known_face_encodings, face_encoding
            )
            best_match_index = np.argmin(face_distances)

            if face_distances[best_match_index] < 0.5:
                name = known_face_names[best_match_index]

        # -------------------------------
        # Liveness Detection Per Person
        # -------------------------------
        is_real = False

        if name != "Unknown":

            if name not in liveness_data:
                liveness_data[name] = {
                    "counter": 0,
                    "blinks": 0,
                    "is_real": False,
                }

            left_eye = face_landmarks["left_eye"]
            right_eye = face_landmarks["right_eye"]

            leftEAR = eye_aspect_ratio(left_eye)
            rightEAR = eye_aspect_ratio(right_eye)
            ear = (leftEAR + rightEAR) / 2.0

            # Debug (uncomment if needed)
            # print(f"{name} EAR:", ear)

            if ear < EYE_AR_THRESH:
                liveness_data[name]["counter"] += 1
            else:
                if liveness_data[name]["counter"] >= EYE_AR_CONSEC_FRAMES:
                    liveness_data[name]["blinks"] += 1
                    liveness_data[name]["is_real"] = True
                    print(f"{name} Blink Detected! Verified.")

                liveness_data[name]["counter"] = 0

            is_real = liveness_data[name]["is_real"]

        # -------------------------------
        # Display Settings
        # -------------------------------
        color = (0, 0, 255)
        label = "Unknown"

        if name != "Unknown":
            if is_real:
                color = (0, 255, 0)
                label = f"{name} (Verified)"
                current_verified_users.append(name)
            else:
                color = (0, 255, 255)
                label = f"{name} (Blink to Verify)"

        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        cv2.putText(frame, label, (left, top - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

    # -------------------------------
    # Attendance Logic
    # -------------------------------
    for user in current_verified_users:
        if user not in active_sessions:
            active_sessions[user] = {
                "in_time": now,
                "last_seen": now
            }
            print(f"Session started for {user}")
        else:
            active_sessions[user]["last_seen"] = now

    users_to_remove = []

    for user, data in active_sessions.items():
        time_since_last_seen = (now - data["last_seen"]).total_seconds()

        if time_since_last_seen > TIMEOUT_SECONDS:
            log_attendance(user, data["in_time"], data["last_seen"])
            users_to_remove.append(user)

    for user in users_to_remove:
        del active_sessions[user]
        if user in liveness_data:
            del liveness_data[user]

    cv2.imshow("Face Recognition Liveness Attendance", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

video_capture.release()
cv2.destroyAllWindows()