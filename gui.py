"""
GUI for Face Recognition Attendance System
Modern Tkinter interface with tabs for different features
"""
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from PIL import Image, ImageTk
import cv2
import threading
from datetime import datetime, date
import config
from database import Database
from face_recognition_module import FaceRecognitionModule


class AttendanceSystemGUI:
    def __init__(self, root):
        """Initialize the GUI"""
        self.root = root
        self.root.title(config.WINDOW_TITLE)
        self.root.geometry("1000x700")
        self.root.configure(bg='#f0f0f0')
        
        # Initialize modules
        self.db = Database()
        self.face_module = FaceRecognitionModule()
        
        # Variables
        self.camera_active = False
        self.current_camera_frame = None
        
        # Create GUI
        self.create_widgets()
        self.refresh_dashboard()
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def create_widgets(self):
        """Create all GUI widgets"""
        # Main container
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = tk.Label(
            main_frame, 
            text="🎓 SISTEM PRESENSI MAHASISWA",
            font=('Arial', 20, 'bold'),
            bg='#f0f0f0',
            fg=config.THEME_COLOR
        )
        title_label.pack(pady=10)
        
        # Create notebook (tabs)
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Create tabs
        self.create_dashboard_tab()
        self.create_registration_tab()
        self.create_attendance_tab()
        self.create_report_tab()
    
    def create_dashboard_tab(self):
        """Create dashboard tab"""
        tab = tk.Frame(self.notebook, bg='white')
        self.notebook.add(tab, text="📊 Dashboard")
        
        # Statistics frame
        stats_frame = tk.LabelFrame(tab, text="Statistik", font=('Arial', 12, 'bold'), bg='white', padx=20, pady=20)
        stats_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Create stat cards
        self.stat_cards = {}
        cards_data = [
            ('total_mahasiswa', 'Total Mahasiswa', '0', config.THEME_COLOR),
            ('mahasiswa_trained', 'Sudah Training', '0', config.SUCCESS_COLOR),
            ('presensi_hari_ini', 'Presensi Hari Ini', '0', config.WARNING_COLOR),
        ]
        
        cards_container = tk.Frame(stats_frame, bg='white')
        cards_container.pack(fill=tk.BOTH, expand=True)
        
        for i, (key, label, value, color) in enumerate(cards_data):
            card = tk.Frame(cards_container, bg=color, padx=20, pady=20)
            card.grid(row=0, column=i, padx=10, pady=10, sticky='nsew')
            cards_container.grid_columnconfigure(i, weight=1)
            
            value_label = tk.Label(card, text=value, font=('Arial', 36, 'bold'), bg=color, fg='white')
            value_label.pack()
            
            text_label = tk.Label(card, text=label, font=('Arial', 12), bg=color, fg='white')
            text_label.pack()
            
            self.stat_cards[key] = value_label
        
        # Refresh button
        refresh_btn = tk.Button(
            stats_frame,
            text="🔄 Refresh Data",
            command=self.refresh_dashboard,
            font=('Arial', 11),
            bg=config.THEME_COLOR,
            fg='white',
            padx=20,
            pady=10,
            cursor='hand2'
        )
        refresh_btn.pack(pady=20)
    
    def create_registration_tab(self):
        """Create student registration tab"""
        tab = tk.Frame(self.notebook, bg='white')
        self.notebook.add(tab, text="📝 Pendaftaran")
        
        # Form frame
        form_frame = tk.LabelFrame(tab, text="Daftar Mahasiswa Baru", font=('Arial', 12, 'bold'), bg='white', padx=30, pady=20)
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # NIM
        tk.Label(form_frame, text="NIM:", font=('Arial', 11), bg='white').grid(row=0, column=0, sticky='w', pady=10)
        self.nim_entry = tk.Entry(form_frame, font=('Arial', 11), width=30)
        self.nim_entry.grid(row=0, column=1, pady=10, padx=10)
        
        # Nama
        tk.Label(form_frame, text="Nama:", font=('Arial', 11), bg='white').grid(row=1, column=0, sticky='w', pady=10)
        self.nama_entry = tk.Entry(form_frame, font=('Arial', 11), width=30)
        self.nama_entry.grid(row=1, column=1, pady=10, padx=10)
        
        # Prodi
        tk.Label(form_frame, text="Program Studi:", font=('Arial', 11), bg='white').grid(row=2, column=0, sticky='w', pady=10)
        self.prodi_entry = tk.Entry(form_frame, font=('Arial', 11), width=30)
        self.prodi_entry.grid(row=2, column=1, pady=10, padx=10)
        
        # Register button
        register_btn = tk.Button(
            form_frame,
            text="✅ Daftar & Training",
            command=self.register_and_train,
            font=('Arial', 12, 'bold'),
            bg=config.SUCCESS_COLOR,
            fg='white',
            padx=30,
            pady=15,
            cursor='hand2'
        )
        register_btn.grid(row=3, column=0, columnspan=2, pady=30)
        
        # Progress frame
        self.progress_frame = tk.LabelFrame(form_frame, text="Progress Training", font=('Arial', 10), bg='white')
        self.progress_frame.grid(row=4, column=0, columnspan=2, sticky='ew', pady=10)
        
        self.progress_label = tk.Label(self.progress_frame, text="Belum ada training", font=('Arial', 10), bg='white')
        self.progress_label.pack(pady=10)
        
        self.progress_bar = ttk.Progressbar(self.progress_frame, length=400, mode='determinate')
        self.progress_bar.pack(pady=10)
    
    def create_attendance_tab(self):
        """Create attendance marking tab"""
        tab = tk.Frame(self.notebook, bg='white')
        self.notebook.add(tab, text="✅ Absensi")
        
        # Main container
        container = tk.Frame(tab, bg='white')
        container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Left side - Camera
        left_frame = tk.LabelFrame(container, text="Camera Feed", font=('Arial', 12, 'bold'), bg='white', padx=10, pady=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        self.camera_label = tk.Label(left_frame, bg='black', width=50, height=25)
        self.camera_label.pack()
        
        # Control buttons
        btn_frame = tk.Frame(left_frame, bg='white')
        btn_frame.pack(pady=10)
        
        self.start_camera_btn = tk.Button(
            btn_frame,
            text="▶ Mulai Absensi",
            command=self.start_attendance,
            font=('Arial', 11, 'bold'),
            bg=config.SUCCESS_COLOR,
            fg='white',
            padx=20,
            pady=10,
            cursor='hand2'
        )
        self.start_camera_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_camera_btn = tk.Button(
            btn_frame,
            text="⏹ Stop",
            command=self.stop_attendance,
            font=('Arial', 11, 'bold'),
            bg=config.ERROR_COLOR,
            fg='white',
            padx=20,
            pady=10,
            cursor='hand2',
            state=tk.DISABLED
        )
        self.stop_camera_btn.pack(side=tk.LEFT, padx=5)
        
        # Right side - Log
        right_frame = tk.LabelFrame(container, text="Log Aktivitas", font=('Arial', 12, 'bold'), bg='white', padx=10, pady=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.log_text = scrolledtext.ScrolledText(right_frame, width=40, height=25, font=('Courier', 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Clear log button
        clear_btn = tk.Button(
            right_frame,
            text="🗑 Clear Log",
            command=lambda: self.log_text.delete('1.0', tk.END),
            font=('Arial', 9),
            bg='#95a5a6',
            fg='white',
            cursor='hand2'
        )
        clear_btn.pack(pady=5)
    
    def create_report_tab(self):
        """Create report tab"""
        tab = tk.Frame(self.notebook, bg='white')
        self.notebook.add(tab, text="📈 Laporan")
        
        # Controls frame
        control_frame = tk.Frame(tab, bg='white')
        control_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(control_frame, text="Filter:", font=('Arial', 11, 'bold'), bg='white').pack(side=tk.LEFT, padx=5)
        
        self.filter_var = tk.StringVar(value="today")
        filters = [
            ("Hari Ini", "today"),
            ("Semua", "all")
        ]
        
        for text, value in filters:
            tk.Radiobutton(
                control_frame,
                text=text,
                variable=self.filter_var,
                value=value,
                font=('Arial', 10),
                bg='white',
                command=self.refresh_report
            ).pack(side=tk.LEFT, padx=5)
        
        refresh_report_btn = tk.Button(
            control_frame,
            text="🔄 Refresh",
            command=self.refresh_report,
            font=('Arial', 10),
            bg=config.THEME_COLOR,
            fg='white',
            padx=15,
            pady=5,
            cursor='hand2'
        )
        refresh_report_btn.pack(side=tk.LEFT, padx=10)
        
        # Table frame
        table_frame = tk.Frame(tab, bg='white')
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Scrollbars
        v_scrollbar = tk.Scrollbar(table_frame, orient=tk.VERTICAL)
        h_scrollbar = tk.Scrollbar(table_frame, orient=tk.HORIZONTAL)
        
        # Treeview
        self.report_tree = ttk.Treeview(
            table_frame,
            columns=('NIM', 'Nama', 'Prodi', 'Tanggal', 'Waktu', 'Status'),
            show='headings',
            yscrollcommand=v_scrollbar.set,
            xscrollcommand=h_scrollbar.set
        )
        
        # Configure scrollbars
        v_scrollbar.config(command=self.report_tree.yview)
        h_scrollbar.config(command=self.report_tree.xview)
        
        # Column headings
        for col in ('NIM', 'Nama', 'Prodi', 'Tanggal', 'Waktu', 'Status'):
            self.report_tree.heading(col, text=col)
            self.report_tree.column(col, width=120)
        
        # Pack widgets
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.report_tree.pack(fill=tk.BOTH, expand=True)
        
        # Load initial data
        self.refresh_report()
    
    def refresh_dashboard(self):
        """Refresh dashboard statistics"""
        stats = self.db.get_statistics()
        self.stat_cards['total_mahasiswa'].config(text=str(stats['total_mahasiswa']))
        self.stat_cards['mahasiswa_trained'].config(text=str(stats['mahasiswa_trained']))
        self.stat_cards['presensi_hari_ini'].config(text=str(stats['presensi_hari_ini']))
    
    def register_and_train(self):
        """Register new student and train face"""
        nim = self.nim_entry.get().strip()
        nama = self.nama_entry.get().strip()
        prodi = self.prodi_entry.get().strip()
        
        # Validation
        if not nim or not nama or not prodi:
            messagebox.showerror("Error", "Semua field harus diisi!")
            return
        
        # Add to database
        success = self.db.add_mahasiswa(nim, nama, prodi)
        if not success:
            messagebox.showerror("Error", "NIM sudah terdaftar!")
            return
        
        # Start training in separate thread
        self.progress_label.config(text="Memulai capture foto...")
        self.progress_bar['value'] = 0
        
        thread = threading.Thread(target=self._train_student, args=(nim, nama))
        thread.daemon = True
        thread.start()
    
    def _train_student(self, nim, nama):
        """Training process (runs in separate thread)"""
        # Capture photos
        self.progress_label.config(text=f"Capturing photos untuk {nama}...")
        success, message = self.face_module.capture_training_photos(nim)
        
        if not success:
            self.root.after(0, lambda: messagebox.showerror("Error", message))
            self.db.delete_mahasiswa(nim)
            return
        
        self.progress_bar['value'] = 50
        
        # Train encodings
        self.progress_label.config(text="Training face encodings...")
        success, message = self.face_module.train_face_encoding(nim)
        
        if not success:
            self.root.after(0, lambda: messagebox.showerror("Error", message))
            self.db.delete_mahasiswa(nim)
            return
        
        # Update database
        self.db.update_mahasiswa_trained(nim, True)
        self.progress_bar['value'] = 100
        self.progress_label.config(text=f"✅ Training berhasil untuk {nama}!")
        
        # Clear form
        self.root.after(0, self._clear_registration_form)
        self.root.after(0, lambda: messagebox.showinfo("Sukses", f"Pendaftaran dan training berhasil!\n\n{message}"))
        self.root.after(0, self.refresh_dashboard)
    
    def _clear_registration_form(self):
        """Clear registration form"""
        self.nim_entry.delete(0, tk.END)
        self.nama_entry.delete(0, tk.END)
        self.prodi_entry.delete(0, tk.END)
        self.progress_bar['value'] = 0
    
    def start_attendance(self):
        """Start attendance marking"""
        self.camera_active = True
        self.start_camera_btn.config(state=tk.DISABLED)
        self.stop_camera_btn.config(state=tk.NORMAL)
        
        self.log_message("=== Absensi dimulai ===")
        
        # Start camera thread
        thread = threading.Thread(target=self._attendance_loop)
        thread.daemon = True
        thread.start()
    
    def stop_attendance(self):
        """Stop attendance marking"""
        self.camera_active = False
        self.start_camera_btn.config(state=tk.NORMAL)
        self.stop_camera_btn.config(state=tk.DISABLED)
        self.log_message("=== Absensi dihentikan ===\n")
    
    def _attendance_loop(self):
        """Attendance camera loop (runs in separate thread)"""
        cap = cv2.VideoCapture(config.CAMERA_INDEX)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAMERA_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAMERA_HEIGHT)
        
        recognized_today = set()  # Track who we've already processed
        frame_count = 0
        
        while self.camera_active:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            display_frame = frame.copy()
            
            # Process every N frames
            if frame_count % config.PROCESS_EVERY_N_FRAMES == 0:
                results = self.face_module.recognize_single_face(frame)
                
                for nim, confidence, (top, right, bottom, left) in results:
                    # Draw rectangle
                    cv2.rectangle(display_frame, (left, top), (right, bottom), (0, 255, 0), 2)
                    cv2.rectangle(display_frame, (left, bottom - 35), (right, bottom), (0, 255, 0), cv2.FILLED)
                    
                    # Get student info
                    student = self.db.get_mahasiswa(nim)
                    if student:
                        label = f"{student['nama']} ({confidence:.2%})"
                        cv2.putText(display_frame, label, (left + 6, bottom - 6),
                                   cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
                        
                        # Mark attendance if not already done
                        if nim not in recognized_today:
                            success, message = self.db.add_presensi(nim)
                            if success:
                                recognized_today.add(nim)
                                self.root.after(0, lambda m=message: self.log_message(f"✅ {m}", "success"))
                                self.root.after(0, self.refresh_report)
                                self.root.after(0, self.refresh_dashboard)
                            else:
                                if "Sudah absen" not in message:
                                    self.root.after(0, lambda m=message: self.log_message(f"⚠ {m}", "warning"))
            
            # Convert to ImageTk
            frame_rgb = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            imgtk = ImageTk.PhotoImage(image=img)
            
            # Update label
            self.root.after(0, lambda: self.camera_label.configure(image=imgtk))
            self.camera_label.image = imgtk
            
            frame_count += 1
        
        cap.release()
        
        # Clear camera display
        self.root.after(0, lambda: self.camera_label.configure(image=''))
    
    def log_message(self, message, level="info"):
        """Add message to log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
    
    def refresh_report(self):
        """Refresh report table"""
        # Clear existing items
        for item in self.report_tree.get_children():
            self.report_tree.delete(item)
        
        # Get data based on filter
        filter_type = self.filter_var.get()
        
        if filter_type == "today":
            today = date.today().strftime('%Y-%m-%d')
            records = self.db.get_presensi_by_date(today)
        else:
            records = self.db.get_presensi_by_date('2000-01-01', '2099-12-31')
        
        # Insert data
        for record in records:
            self.report_tree.insert('', tk.END, values=(
                record['nim'],
                record['nama'],
                record['prodi'],
                record['tanggal'],
                record['waktu'],
                record['status']
            ))
    
    def on_closing(self):
        """Handle window close event"""
        self.camera_active = False
        self.db.close()
        self.root.destroy()


def main():
    """Main function to run the GUI"""
    root = tk.Tk()
    app = AttendanceSystemGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
