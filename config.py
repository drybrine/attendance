"""
Configuration file for Face Recognition Attendance System
"""
import os

# Base directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_DIR = os.path.join(BASE_DIR, 'database')
DATASET_DIR = os.path.join(BASE_DIR, 'dataset')
FACES_DIR = os.path.join(DATASET_DIR, 'faces')

# Database
DATABASE_PATH = os.path.join(DATABASE_DIR, 'attendance.db')

# Face recognition
ENCODINGS_PATH = os.path.join(DATASET_DIR, 'encodings.pkl')
FACE_DETECTION_MODEL = 'hog'  # 'hog' is faster, 'cnn' is more accurate
RECOGNITION_TOLERANCE = 0.6  # Lower is more strict (0.6 is default)
MIN_FACE_SIZE = (30, 30)  # Minimum face size to detect

# Training
NUM_TRAINING_PHOTOS = 30  # Number of photos to capture per student
PHOTO_CAPTURE_DELAY = 0.1  # Delay between captures in seconds

# Camera settings
CAMERA_INDEX = 0  # Default camera
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
PROCESS_EVERY_N_FRAMES = 3  # Process every N frames for performance

# GUI settings
WINDOW_TITLE = "Sistem Presensi Mahasiswa - Face Recognition"
THEME_COLOR = "#2E86DE"
SUCCESS_COLOR = "#10AC84"
ERROR_COLOR = "#EE5A6F"
WARNING_COLOR = "#F79F1F"

# Attendance settings
MAX_ATTENDANCE_PER_DAY = 1  # Maximum number of attendance records per day per student
LATE_TIME_THRESHOLD = "08:00:00"  # Time threshold for late attendance

# Create directories if they don't exist
os.makedirs(DATABASE_DIR, exist_ok=True)
os.makedirs(DATASET_DIR, exist_ok=True)
os.makedirs(FACES_DIR, exist_ok=True)
