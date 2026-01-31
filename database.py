"""
Database operations for Face Recognition Attendance System
Using SQLite for data persistence
"""
import sqlite3
from datetime import datetime, date
import config
from typing import List, Tuple, Optional


class Database:
    def __init__(self):
        """Initialize database connection and create tables if they don't exist"""
        self.conn = sqlite3.connect(config.DATABASE_PATH)
        self.conn.row_factory = sqlite3.Row  # Enable column access by name
        self.cursor = self.conn.cursor()
        self.create_tables()
    
    def create_tables(self):
        """Create database tables if they don't exist"""
        # Table for students
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS mahasiswa (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nim TEXT UNIQUE NOT NULL,
                nama TEXT NOT NULL,
                prodi TEXT NOT NULL,
                tanggal_daftar TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_trained BOOLEAN DEFAULT 0
            )
        ''')
        
        # Table for attendance records
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS presensi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nim TEXT NOT NULL,
                tanggal DATE NOT NULL,
                waktu TIME NOT NULL,
                status TEXT DEFAULT 'Hadir',
                foto_path TEXT,
                FOREIGN KEY (nim) REFERENCES mahasiswa(nim),
                UNIQUE(nim, tanggal)
            )
        ''')
        
        self.conn.commit()
    
    def add_mahasiswa(self, nim: str, nama: str, prodi: str) -> bool:
        """
        Add a new student to the database
        Returns True if successful, False if NIM already exists
        """
        try:
            self.cursor.execute('''
                INSERT INTO mahasiswa (nim, nama, prodi)
                VALUES (?, ?, ?)
            ''', (nim, nama, prodi))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def update_mahasiswa_trained(self, nim: str, is_trained: bool = True):
        """Update the training status of a student"""
        self.cursor.execute('''
            UPDATE mahasiswa
            SET is_trained = ?
            WHERE nim = ?
        ''', (is_trained, nim))
        self.conn.commit()
    
    def get_mahasiswa(self, nim: str) -> Optional[dict]:
        """Get student information by NIM"""
        self.cursor.execute('''
            SELECT * FROM mahasiswa WHERE nim = ?
        ''', (nim,))
        row = self.cursor.fetchone()
        if row:
            return dict(row)
        return None
    
    def get_all_mahasiswa(self) -> List[dict]:
        """Get all students from the database"""
        self.cursor.execute('SELECT * FROM mahasiswa ORDER BY tanggal_daftar DESC')
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_trained_mahasiswa(self) -> List[dict]:
        """Get all students who have been trained"""
        self.cursor.execute('SELECT * FROM mahasiswa WHERE is_trained = 1')
        return [dict(row) for row in self.cursor.fetchall()]
    
    def delete_mahasiswa(self, nim: str) -> bool:
        """Delete a student and their attendance records"""
        try:
            # Delete attendance records first
            self.cursor.execute('DELETE FROM presensi WHERE nim = ?', (nim,))
            # Delete student
            self.cursor.execute('DELETE FROM mahasiswa WHERE nim = ?', (nim,))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error deleting student: {e}")
            return False
    
    def add_presensi(self, nim: str, status: str = 'Hadir', foto_path: str = None) -> Tuple[bool, str]:
        """
        Add attendance record for a student
        Returns (success: bool, message: str)
        """
        today = date.today().strftime('%Y-%m-%d')
        current_time = datetime.now().strftime('%H:%M:%S')
        
        # Check if student exists
        student = self.get_mahasiswa(nim)
        if not student:
            return False, "Mahasiswa tidak ditemukan"
        
        # Check if already marked attendance today
        self.cursor.execute('''
            SELECT * FROM presensi
            WHERE nim = ? AND tanggal = ?
        ''', (nim, today))
        
        if self.cursor.fetchone():
            return False, f"Sudah absen hari ini"
        
        # Determine status based on time
        if current_time > config.LATE_TIME_THRESHOLD:
            status = 'Terlambat'
        
        try:
            self.cursor.execute('''
                INSERT INTO presensi (nim, tanggal, waktu, status, foto_path)
                VALUES (?, ?, ?, ?, ?)
            ''', (nim, today, current_time, status, foto_path))
            self.conn.commit()
            return True, f"Presensi berhasil: {student['nama']} ({status})"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def get_presensi_today(self) -> List[dict]:
        """Get all attendance records for today"""
        today = date.today().strftime('%Y-%m-%d')
        self.cursor.execute('''
            SELECT p.*, m.nama, m.prodi
            FROM presensi p
            JOIN mahasiswa m ON p.nim = m.nim
            WHERE p.tanggal = ?
            ORDER BY p.waktu DESC
        ''', (today,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_presensi_by_date(self, start_date: str, end_date: str = None) -> List[dict]:
        """Get attendance records between dates"""
        if end_date is None:
            end_date = start_date
        
        self.cursor.execute('''
            SELECT p.*, m.nama, m.prodi
            FROM presensi p
            JOIN mahasiswa m ON p.nim = m.nim
            WHERE p.tanggal BETWEEN ? AND ?
            ORDER BY p.tanggal DESC, p.waktu DESC
        ''', (start_date, end_date))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_presensi_by_nim(self, nim: str) -> List[dict]:
        """Get all attendance records for a specific student"""
        self.cursor.execute('''
            SELECT * FROM presensi
            WHERE nim = ?
            ORDER BY tanggal DESC, waktu DESC
        ''', (nim,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_statistics(self) -> dict:
        """Get overall statistics"""
        stats = {}
        
        # Total students
        self.cursor.execute('SELECT COUNT(*) as count FROM mahasiswa')
        stats['total_mahasiswa'] = self.cursor.fetchone()['count']
        
        # Trained students
        self.cursor.execute('SELECT COUNT(*) as count FROM mahasiswa WHERE is_trained = 1')
        stats['mahasiswa_trained'] = self.cursor.fetchone()['count']
        
        # Today's attendance
        today = date.today().strftime('%Y-%m-%d')
        self.cursor.execute('SELECT COUNT(*) as count FROM presensi WHERE tanggal = ?', (today,))
        stats['presensi_hari_ini'] = self.cursor.fetchone()['count']
        
        # Total attendance records
        self.cursor.execute('SELECT COUNT(*) as count FROM presensi')
        stats['total_presensi'] = self.cursor.fetchone()['count']
        
        return stats
    
    def close(self):
        """Close database connection"""
        self.conn.close()


# Test function
if __name__ == "__main__":
    db = Database()
    print("Database initialized successfully!")
    stats = db.get_statistics()
    print(f"Statistics: {stats}")
    db.close()
