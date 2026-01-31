# 🎓 Sistem Presensi Mahasiswa - Face Recognition

Aplikasi Python untuk sistem presensi mahasiswa otomatis menggunakan teknologi face recognition.

## ✨ Fitur

1. **📝 Pendaftaran Mahasiswa**
   - Input data: NIM, Nama, Program Studi
   - Otomatis capture foto untuk training
   - Simpan ke database SQLite

2. **🎓 Training Wajah**
   - Capture 30 foto dari berbagai sudut
   - Generate face encodings menggunakan deep learning
   - Otomatis setelah pendaftaran

3. **✅ Absensi Otomatis**
   - Real-time face recognition via webcam
   - Deteksi dan tandai kehadiran otomatis
   - Cegah duplikasi (max 1x per hari)
   - Status: Hadir / Terlambat (berdasarkan waktu)

4. **📊 Dashboard & Laporan**
   - Statistik kehadiran real-time
   - Laporan presensi dengan filter
   - Export data (future feature)

## 🔧 Teknologi

- **Python 3.8+**
- **OpenCV** - Akses webcam dan image processing
- **face_recognition** - Face detection & recognition
- **SQLite** - Database portable
- **Tkinter** - GUI interface

## 📦 Instalasi

### 1. Install Python
Pastikan Python 3.8 atau lebih baru sudah terinstall.

### 2. Install Dependencies

**Windows:**
```bash
# Install Visual C++ Build Tools terlebih dahulu (diperlukan untuk dlib)
# Download dari: https://visualstudio.microsoft.com/visual-cpp-build-tools/

# Install dependencies
pip install -r requirements.txt
```

**Jika terjadi masalah dengan `face_recognition`**, gunakan alternatif:
```bash
pip install opencv-python opencv-contrib-python pillow numpy
```

## 🚀 Cara Menjalankan

```bash
python main.py
```

atau

```bash
python gui.py
```

## 📖 Cara Menggunakan

### 1. Pendaftaran Mahasiswa Baru

1. Buka tab **"📝 Pendaftaran"**
2. Isi formulir:
   - NIM (harus unique)
   - Nama lengkap
   - Program Studi
3. Klik **"✅ Daftar & Training"**
4. Webcam akan terbuka otomatis
5. Posisikan wajah di depan kamera
6. Sistem akan capture 30 foto secara otomatis
7. Tunggu proses training selesai
8. Mahasiswa siap untuk absensi!

**Tips saat training:**
- Pastikan pencahayaan cukup
- Posisikan wajah di berbagai sudut (kiri, kanan, normal)
- Hindari ada orang lain di frame
- Jangan gunakan kacamata hitam atau masker

### 2. Absensi Otomatis

1. Buka tab **"✅ Absensi"**
2. Klik **"▶ Mulai Absensi"**
3. Webcam akan aktif
4. Mahasiswa yang sudah training cukup berdiri di depan kamera
5. Sistem akan otomatis mendeteksi dan mencatat kehadiran
6. Log aktivitas akan muncul di panel kanan
7. Klik **"⏹ Stop"** untuk menghentikan

**Catatan:**
- Setiap mahasiswa hanya bisa absen 1x per hari
- Keterlambatan ditandai jika absen setelah jam 08:00

### 3. Lihat Laporan

1. Buka tab **"📈 Laporan"**
2. Pilih filter:
   - **Hari Ini** - Presensi hari ini saja
   - **Semua** - Semua riwayat presensi
3. Klik **"🔄 Refresh"** untuk update data

### 4. Dashboard

- Lihat statistik di tab **"📊 Dashboard"**
- Total mahasiswa terdaftar
- Jumlah yang sudah training
- Presensi hari ini

## 📁 Struktur Folder

```
magnetic-nova/
├── main.py                    # Entry point
├── gui.py                     # GUI interface (Tkinter)
├── database.py                # Database operations (SQLite)
├── face_recognition_module.py # Face recognition logic
├── config.py                  # Konfigurasi
├── requirements.txt           # Dependencies
├── database/
│   └── attendance.db          # Database file (auto-created)
└── dataset/
    ├── encodings.pkl          # Face encodings (auto-created)
    └── faces/
        └── {nim}/             # Folder foto per mahasiswa
            ├── {nim}_000.jpg
            ├── {nim}_001.jpg
            └── ...
```

## ⚙️ Konfigurasi

Edit `config.py` untuk mengubah setting:

```python
# Face recognition
RECOGNITION_TOLERANCE = 0.6  # 0.6 = default, lebih rendah = lebih ketat
NUM_TRAINING_PHOTOS = 30     # Jumlah foto untuk training
FACE_DETECTION_MODEL = 'hog' # 'hog' = cepat, 'cnn' = akurat

# Camera
CAMERA_INDEX = 0             # 0 = webcam default
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480

# Attendance
LATE_TIME_THRESHOLD = "08:00:00"  # Batas waktu terlambat
```

## 🐛 Troubleshooting

### Error: "dlib not found" atau "CMake required"
**Solusi:**
1. Install Visual C++ Build Tools
2. Atau gunakan alternatif tanpa `face_recognition`:
   ```bash
   pip install opencv-contrib-python
   ```

### Error: "Camera not found"
**Solusi:**
- Pastikan webcam terhubung
- Coba ubah `CAMERA_INDEX` di `config.py` (0, 1, 2, dst)
- Pastikan aplikasi memiliki permission mengakses kamera

### Wajah tidak terdeteksi
**Solusi:**
- Pastikan pencahayaan cukup
- Jarak ideal: 50-100 cm dari kamera
- Coba ubah `FACE_DETECTION_MODEL` ke 'cnn' untuk akurasi lebih baik

### Recognition tidak akurat
**Solusi:**
- Re-training dengan foto lebih banyak
- Turunkan `RECOGNITION_TOLERANCE` (misal 0.5)
- Pastikan foto training berkualitas baik

## 📝 Database Schema

**Table: mahasiswa**
- id (INTEGER PRIMARY KEY)
- nim (TEXT UNIQUE)
- nama (TEXT)
- prodi (TEXT)
- tanggal_daftar (TIMESTAMP)
- is_trained (BOOLEAN)

**Table: presensi**
- id (INTEGER PRIMARY KEY)
- nim (TEXT FOREIGN KEY)
- tanggal (DATE)
- waktu (TIME)
- status (TEXT)
- foto_path (TEXT)

## 🔐 Keamanan & Privacy

- Data tersimpan secara lokal di SQLite
- Face encodings dienkripsi dalam format pickle
- Foto training tersimpan di folder lokal
- Tidak ada data yang dikirim ke server

## 🎯 Future Improvements

- [ ] Export laporan ke CSV/Excel
- [ ] Export laporan ke PDF
- [ ] Notifikasi suara saat absen berhasil
- [ ] Multi-camera support
- [ ] Cloud backup database
- [ ] Web-based dashboard
- [ ] Mobile app integration
- [ ] QR Code alternative untuk absen

## 📄 Lisensi

MIT License - Bebas digunakan untuk keperluan pendidikan dan komersial.

## 👨‍💻 Developer

Dibuat dengan ❤️ menggunakan Python dan Face Recognition

---

**Selamat menggunakan Sistem Presensi Mahasiswa!** 🎓
