import face_recognition
import os
import numpy as np

known_faces_dir = "surya"

print(f"Numpy version: {np.__version__}")

if not os.path.exists(known_faces_dir):
    print(f"Directory {known_faces_dir} does not exist.")
    exit()

files = os.listdir(known_faces_dir)
if not files:
    print(f"No files in {known_faces_dir}")
    exit()

for file_name in files:
    image_path = os.path.join(known_faces_dir, file_name)
    print(f"Loading {image_path}...")
    try:
        image = face_recognition.load_image_file(image_path)
        print(f"  Shape: {image.shape}")
        print(f"  Dtype: {image.dtype}")
        
        # Try to force convert to uint8 if not
        if image.dtype != np.uint8:
            print("  Converting to uint8...")
            image = image.astype(np.uint8)
            
        print("  Attempting to get encodings...")
        try:
            encodings = face_recognition.face_encodings(image)
            print(f"  Success! Found {len(encodings)} faces.")
        except Exception as e:
            print(f"  Error getting encodings: {e}")
            
    except Exception as e:
        print(f"  Error loading image: {e}")
