"""
Sistem Presensi Mahasiswa - Face Recognition
Main entry point
"""
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui import main

if __name__ == "__main__":
    print("=" * 60)
    print("  SISTEM PRESENSI MAHASISWA - FACE RECOGNITION")
    print("=" * 60)
    print()
    print("Memulai aplikasi...")
    print()
    
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nAplikasi dihentikan oleh user.")
    except Exception as e:
        print(f"\n\nError: {e}")
        import traceback
        traceback.print_exc()
