"""
Face Recognition Module for Attendance System
Handles face detection, training, and recognition
"""
import cv2
import face_recognition
import pickle
import os
import numpy as np
from datetime import datetime
import config
from typing import List, Tuple, Optional


class FaceRecognitionModule:
    def __init__(self):
        """Initialize the face recognition module"""
        self.known_face_encodings = []
        self.known_face_names = []
        self.load_encodings()
    
    def load_encodings(self):
        """Load face encodings from pickle file"""
        if os.path.exists(config.ENCODINGS_PATH):
            try:
                with open(config.ENCODINGS_PATH, 'rb') as f:
                    data = pickle.load(f)
                    self.known_face_encodings = data.get('encodings', [])
                    self.known_face_names = data.get('names', [])
                print(f"Loaded {len(self.known_face_names)} face encodings")
            except Exception as e:
                print(f"Error loading encodings: {e}")
                self.known_face_encodings = []
                self.known_face_names = []
        else:
            print("No encodings file found. Starting fresh.")
            self.known_face_encodings = []
            self.known_face_names = []
    
    def save_encodings(self):
        """Save face encodings to pickle file"""
        data = {
            'encodings': self.known_face_encodings,
            'names': self.known_face_names
        }
        with open(config.ENCODINGS_PATH, 'wb') as f:
            pickle.dump(data, f)
        print(f"Saved {len(self.known_face_names)} face encodings")
    
    def capture_training_photos(self, nim: str, callback=None) -> Tuple[bool, str]:
        """
        Capture multiple photos for training
        Returns (success: bool, message: str)
        callback(frame, count) - optional callback for GUI updates
        """
        # Create directory for this student
        student_dir = os.path.join(config.FACES_DIR, nim)
        os.makedirs(student_dir, exist_ok=True)
        
        # Open camera
        cap = cv2.VideoCapture(config.CAMERA_INDEX)
        if not cap.isOpened():
            return False, "Tidak dapat membuka kamera"
        
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAMERA_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAMERA_HEIGHT)
        
        photo_count = 0
        frame_count = 0
        
        print(f"Capturing {config.NUM_TRAINING_PHOTOS} photos for training...")
        print("Posisikan wajah Anda di depan kamera dan tunjukkan berbagai sudut.")
        
        while photo_count < config.NUM_TRAINING_PHOTOS:
            ret, frame = cap.read()
            if not ret:
                cap.release()
                return False, "Gagal membaca frame dari kamera"
            
            # Mirror the frame for better UX
            frame = cv2.flip(frame, 1)
            
            # Detect faces in the frame
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_frame, model=config.FACE_DETECTION_MODEL)
            
            # Draw rectangle around faces
            display_frame = frame.copy()
            for (top, right, bottom, left) in face_locations:
                cv2.rectangle(display_frame, (left, top), (right, bottom), (0, 255, 0), 2)
            
            # Display progress
            progress_text = f"Photos: {photo_count}/{config.NUM_TRAINING_PHOTOS}"
            cv2.putText(display_frame, progress_text, (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            if len(face_locations) == 0:
                cv2.putText(display_frame, "Tidak ada wajah terdeteksi!", (10, 60), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            elif len(face_locations) > 1:
                cv2.putText(display_frame, "Terlalu banyak wajah! Pastikan hanya 1 orang.", (10, 60), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 165, 255), 2)
            
            # Call callback if provided (for GUI)
            if callback:
                callback(display_frame, photo_count)
            else:
                cv2.imshow('Training - Press Q to quit', display_frame)
            
            # Capture photo every few frames if exactly one face is detected
            if len(face_locations) == 1 and frame_count % 5 == 0:
                photo_path = os.path.join(student_dir, f"{nim}_{photo_count:03d}.jpg")
                cv2.imwrite(photo_path, frame)
                photo_count += 1
                print(f"Captured photo {photo_count}/{config.NUM_TRAINING_PHOTOS}")
            
            frame_count += 1
            
            # Check for quit key
            if cv2.waitKey(1) & 0xFF == ord('q'):
                cap.release()
                cv2.destroyAllWindows()
                if photo_count < config.NUM_TRAINING_PHOTOS:
                    return False, f"Training dibatalkan. Hanya {photo_count} foto yang diambil."
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        if photo_count >= config.NUM_TRAINING_PHOTOS:
            return True, f"Berhasil mengambil {photo_count} foto untuk training"
        else:
            return False, f"Gagal mengambil cukup foto. Hanya {photo_count} foto yang didapat."
    
    def train_face_encoding(self, nim: str) -> Tuple[bool, str]:
        """
        Generate face encodings from captured photos
        Returns (success: bool, message: str)
        """
        student_dir = os.path.join(config.FACES_DIR, nim)
        
        if not os.path.exists(student_dir):
            return False, "Folder foto tidak ditemukan"
        
        # Get all image files
        image_files = [f for f in os.listdir(student_dir) if f.endswith(('.jpg', '.jpeg', '.png'))]
        
        if len(image_files) == 0:
            return False, "Tidak ada foto untuk training"
        
        print(f"Training dengan {len(image_files)} foto...")
        encodings = []
        
        for img_file in image_files:
            img_path = os.path.join(student_dir, img_file)
            image = face_recognition.load_image_file(img_path)
            
            # Get face encodings
            face_encodings = face_recognition.face_encodings(image)
            
            if len(face_encodings) > 0:
                encodings.append(face_encodings[0])
        
        if len(encodings) == 0:
            return False, "Tidak ada wajah yang dapat di-encode"
        
        # Remove old encodings for this NIM if exists
        indices_to_remove = [i for i, name in enumerate(self.known_face_names) if name == nim]
        for index in sorted(indices_to_remove, reverse=True):
            del self.known_face_encodings[index]
            del self.known_face_names[index]
        
        # Add new encodings
        for encoding in encodings:
            self.known_face_encodings.append(encoding)
            self.known_face_names.append(nim)
        
        # Save to file
        self.save_encodings()
        
        return True, f"Training berhasil! {len(encodings)} encoding dibuat dari {len(image_files)} foto"
    
    def recognize_face_from_camera(self, callback=None, on_recognized=None) -> None:
        """
        Real-time face recognition from camera
        callback(frame, detected_names) - optional callback for GUI updates
        on_recognized(nim, name) - callback when face is recognized
        """
        cap = cv2.VideoCapture(config.CAMERA_INDEX)
        if not cap.isOpened():
            print("Tidak dapat membuka kamera")
            return
        
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAMERA_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAMERA_HEIGHT)
        
        frame_count = 0
        process_this_frame = True
        
        print("Face recognition started. Press 'q' to quit.")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Mirror the frame
            frame = cv2.flip(frame, 1)
            
            # Process every N frames for performance
            if frame_count % config.PROCESS_EVERY_N_FRAMES == 0:
                process_this_frame = True
            else:
                process_this_frame = False
            
            detected_names = []
            
            if process_this_frame:
                # Resize frame for faster processing
                small_frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
                rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
                
                # Find faces
                face_locations = face_recognition.face_locations(rgb_small_frame, model=config.FACE_DETECTION_MODEL)
                face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
                
                for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                    # Scale back up face locations
                    top *= 2
                    right *= 2
                    bottom *= 2
                    left *= 2
                    
                    # Compare with known faces
                    matches = face_recognition.compare_faces(
                        self.known_face_encodings, 
                        face_encoding, 
                        tolerance=config.RECOGNITION_TOLERANCE
                    )
                    name = "Unknown"
                    confidence = 0
                    
                    if len(self.known_face_encodings) > 0:
                        # Get face distances
                        face_distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
                        best_match_index = np.argmin(face_distances)
                        
                        if matches[best_match_index]:
                            name = self.known_face_names[best_match_index]
                            confidence = 1 - face_distances[best_match_index]
                            detected_names.append(name)
                            
                            # Call recognition callback
                            if on_recognized:
                                on_recognized(name, confidence)
                    
                    # Draw rectangle and label
                    color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
                    cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                    
                    # Draw label background
                    cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
                    
                    # Draw text
                    label = f"{name}"
                    if confidence > 0:
                        label += f" ({confidence:.2%})"
                    
                    cv2.putText(frame, label, (left + 6, bottom - 6), 
                               cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
            
            # Call callback if provided
            if callback:
                callback(frame, detected_names)
            else:
                cv2.imshow('Face Recognition - Press Q to quit', frame)
            
            # Check for quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            
            frame_count += 1
        
        cap.release()
        cv2.destroyAllWindows()
    
    def recognize_single_face(self, frame):
        """
        Recognize faces in a single frame
        Returns list of (nim, confidence, location) tuples
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb_frame, model=config.FACE_DETECTION_MODEL)
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
        
        results = []
        
        for location, face_encoding in zip(face_locations, face_encodings):
            if len(self.known_face_encodings) == 0:
                continue
            
            matches = face_recognition.compare_faces(
                self.known_face_encodings, 
                face_encoding, 
                tolerance=config.RECOGNITION_TOLERANCE
            )
            
            if True in matches:
                face_distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
                best_match_index = np.argmin(face_distances)
                
                if matches[best_match_index]:
                    nim = self.known_face_names[best_match_index]
                    confidence = 1 - face_distances[best_match_index]
                    results.append((nim, confidence, location))
        
        return results


# Test function
if __name__ == "__main__":
    fr = FaceRecognitionModule()
    print(f"Loaded {len(fr.known_face_names)} known faces")
