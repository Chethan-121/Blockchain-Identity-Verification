import face_recognition
import os

def compare_face(uploaded_img_path, known_folder_path):
    """
    Compares the uploaded image with all known faces in a folder.
    
    Returns:
        bool: True if any match is found, else False.
    """

    # Load the uploaded image
    try:
        uploaded_image = face_recognition.load_image_file(uploaded_img_path)
        uploaded_encoding = face_recognition.face_encodings(uploaded_image)
        if not uploaded_encoding:
            print("❌ No face found in uploaded image.")
            return False
        uploaded_encoding = uploaded_encoding[0]
    except Exception as e:
        print(f"❌ Error loading uploaded image: {e}")
        return False

    # Iterate through known images
    try:
        for filename in os.listdir(known_folder_path):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                known_image_path = os.path.join(known_folder_path, filename)
                known_image = face_recognition.load_image_file(known_image_path)
                known_encodings = face_recognition.face_encodings(known_image)
                if not known_encodings:
                    continue
                known_encoding = known_encodings[0]

                match = face_recognition.compare_faces([known_encoding], uploaded_encoding)[0]
                if match:
                    print(f"✅ Match found with {filename}")
                    return True
    except Exception as e:
        print(f"❌ Error comparing faces: {e}")
        return False

    print("❌ No match found.")
    return False
