@echo off
echo ============================================================
echo   INSTALASI SISTEM PRESENSI MAHASISWA - FACE RECOGNITION
echo ============================================================
echo.

echo [1/3] Checking Python installation...
python --version
if %errorlevel% neq 0 (
    echo ERROR: Python tidak ditemukan!
    echo Silakan install Python 3.8+ terlebih dahulu dari python.org
    pause
    exit /b 1
)
echo Python OK!
echo.

echo [2/3] Installing dependencies...
echo.
echo CATATAN: Jika terjadi error saat install face_recognition,
echo install Visual C++ Build Tools terlebih dahulu dari:
echo https://visualstudio.microsoft.com/visual-cpp-build-tools/
echo.
pause

python -m pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo.
    echo ============================================================
    echo WARNING: Ada error saat instalasi!
    echo ============================================================
    echo.
    echo Jika error pada 'dlib' atau 'face_recognition':
    echo 1. Install Visual C++ Build Tools
    echo 2. Atau coba: pip install --upgrade pip
    echo 3. Atau gunakan: pip install opencv-contrib-python
    echo.
    pause
)

echo.
echo [3/3] Testing installation...
python -c "import cv2; print('OpenCV:', cv2.__version__)"
python -c "import PIL; print('Pillow: OK')"
python -c "import numpy; print('NumPy:', numpy.__version__)"

echo.
echo ============================================================
echo   INSTALASI SELESAI!
echo ============================================================
echo.
echo Untuk menjalankan aplikasi:
echo   python main.py
echo.
echo Baca README.md untuk panduan lengkap!
echo.
pause
