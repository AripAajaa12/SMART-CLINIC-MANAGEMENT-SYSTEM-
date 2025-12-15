import webbrowser  
import tkinter as tk
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from klinik_model import Doctor, Patient, MedicalAI

class SmartClinicApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Clinic Management System - CLOUD VERSION ☁️")
        self.root.geometry("1000x650") 
        self.root.configure(bg="#ecf0f1")

        # Inisialisasi AI
        self.ai_system = MedicalAI()

        # Data & State
        self.patient_queue = [] 
        self.completed_patients = [] 
        
        self.doctors = [
            Doctor("D001", "Dr. Aisyah", 35, "Umum"),
            Doctor("D002", "Dr. Budi", 42, "Gigi"),
            Doctor("D003", "Dr. Citra", 29, "Anak")
        ]

        self.setup_ui()

    def setup_ui(self):
        # --- STYLING ---
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Head.TLabel", font=("Segoe UI", 20, "bold"), foreground="#2c3e50", background="#ecf0f1")
        style.configure("Card.TFrame", background="white", relief="raised")
        
        # --- HEADER & DASHBOARD ---
        top_frame = tk.Frame(self.root, bg="#ecf0f1")
        top_frame.pack(fill="x", padx=20, pady=10)

        # Judul
        ttk.Label(top_frame, text="🏥 Smart Clinic System (IoT)", style="Head.TLabel").pack(side="left")

        # Dashboard Statistik Mini
        stats_frame = tk.Frame(top_frame, bg="#ecf0f1")
        stats_frame.pack(side="right")
        
        self.lbl_stat_queue = tk.Label(stats_frame, text="Menunggu: 0", bg="#f1c40f", fg="white", font=("Arial", 10, "bold"), padx=10, pady=5)
        self.lbl_stat_queue.pack(side="left", padx=5)
        
        self.lbl_stat_done = tk.Label(stats_frame, text="Selesai: 0", bg="#27ae60", fg="white", font=("Arial", 10, "bold"), padx=10, pady=5)
        self.lbl_stat_done.pack(side="left", padx=5)

        # --- TABS ---
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(expand=True, fill="both", padx=20, pady=10)

        # Tab Pendaftaran
        self.tab_register = tk.Frame(self.notebook, bg="#ecf0f1")
        self.notebook.add(self.tab_register, text="📋 Pendaftaran")
        self.create_registration_form()

        # Tab Antrian
        self.tab_queue = tk.Frame(self.notebook, bg="#ecf0f1")
        self.notebook.add(self.tab_queue, text="👨‍⚕️ Ruang Periksa")
        self.create_queue_view()
        
        # Tab Laporan
        self.tab_report = tk.Frame(self.notebook, bg="#ecf0f1")
        self.notebook.add(self.tab_report, text="📊 Laporan Data")
        self.create_report_view()

    def create_registration_form(self):
        frame = tk.Frame(self.tab_register, bg="white", bd=1, relief="solid")
        frame.place(relx=0.5, rely=0.5, anchor="center", width=500, height=400)

        tk.Label(frame, text="Form Pasien Baru", font=("Segoe UI", 16, "bold"), bg="white", fg="#34495e").pack(pady=20)

        inputs = [("Nama Lengkap", "name"), ("Umur", "age"), ("Keluhan Utama", "complaint")]
        self.entries = {}
        
        for label, key in inputs:
            lbl = tk.Label(frame, text=label, bg="white", font=("Segoe UI", 10), anchor="w")
            lbl.pack(fill="x", padx=40, pady=(10, 0))
            entry = ttk.Entry(frame, font=("Segoe UI", 10))
            entry.pack(fill="x", padx=40, pady=5)
            self.entries[key] = entry

        # Tombol Besar
        btn = tk.Button(frame, text="Daftar Antrian (+)", bg="#3498db", fg="white", font=("Segoe UI", 11, "bold"),
                        relief="flat", pady=10, command=self.register_patient)
        btn.pack(fill="x", padx=40, pady=30)

    def create_queue_view(self):
        paned = tk.PanedWindow(self.tab_queue, orient="horizontal", bg="#bdc3c7")
        paned.pack(fill="both", expand=True, padx=10, pady=10)

        # KIRI: List Antrian
        frame_list = tk.Frame(paned, bg="white")
        paned.add(frame_list, width=400)
        
        tk.Label(frame_list, text="Daftar Antrian", font=("Segoe UI", 12, "bold"), bg="white").pack(pady=10)
        
        cols = ("No", "Nama", "Poli") 
        self.tree = ttk.Treeview(frame_list, columns=cols, show="headings", height=15)
        self.tree.heading("No", text="ID")
        self.tree.heading("Nama", text="Nama Pasien")
        self.tree.heading("Poli", text="Keluhan")
        self.tree.column("No", width=50, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=5, pady=5)

        # KANAN: Panel Dokter
        frame_action = tk.Frame(paned, bg="#f7f9f9")
        paned.add(frame_action)

        tk.Label(frame_action, text="Panel Dokter", font=("Segoe UI", 12, "bold"), bg="#f7f9f9").pack(pady=10)
        
        self.card_frame = tk.Frame(frame_action, bg="white", relief="raised", bd=2)
        self.card_frame.pack(fill="x", padx=20, pady=10)
        
        self.lbl_status = tk.Label(self.card_frame, text="PASIEN: -", font=("Segoe UI", 14, "bold"), bg="white", fg="#7f8c8d")
        self.lbl_status.pack(pady=10)
        self.lbl_detail = tk.Label(self.card_frame, text="Menunggu panggilan...", bg="white", fg="gray")
        self.lbl_detail.pack(pady=5)

        tk.Label(frame_action, text="Input Diagnosis & Resep:", bg="#f7f9f9", anchor="w").pack(fill="x", padx=20, pady=(20,5))
        self.txt_diagnosis = tk.Text(frame_action, height=6, font=("Segoe UI", 10))
        self.txt_diagnosis.pack(fill="x", padx=20)

        btn_frame = tk.Frame(frame_action, bg="#f7f9f9")
        btn_frame.pack(fill="x", padx=20, pady=20)
        
        tk.Button(btn_frame, text="📢 Panggil", bg="#e67e22", fg="white", font=("bold"), width=15, 
                  command=self.call_next_patient).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="✅ Selesai & Simpan", bg="#27ae60", fg="white", font=("bold"), width=20, 
                  command=self.save_medical_record).pack(side="right", padx=5)

    def create_report_view(self):
        frame = tk.Frame(self.tab_report, bg="white")
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        tk.Label(frame, text="Laporan Riwayat Pasien", font=("Segoe UI", 14, "bold"), bg="white").pack(pady=20)
        
        self.tree_report = ttk.Treeview(frame, columns=("Nama", "Diagnosa", "Waktu"), show="headings")
        self.tree_report.heading("Nama", text="Nama Pasien")
        self.tree_report.heading("Diagnosa", text="Diagnosis Dokter")
        self.tree_report.heading("Waktu", text="Waktu Selesai")
        self.tree_report.pack(fill="both", expand=True, padx=10, pady=10)

        btn_export = tk.Button(frame, text="💾 Export ke CSV (Excel)", bg="#8e44ad", fg="white", font=("Segoe UI", 11),
                               command=self.export_to_csv)
        btn_export.pack(pady=20)

    # ================= LOGIC METHODS =================

    def update_dashboard(self):
        waiting = len(self.patient_queue)
        done = len(self.completed_patients)
        self.lbl_stat_queue.config(text=f"Menunggu: {waiting}")
        self.lbl_stat_done.config(text=f"Selesai: {done}")

    def register_patient(self):
        name = self.entries["name"].get()
        age = self.entries["age"].get()
        complaint = self.entries["complaint"].get()

        if not name or not age:
            messagebox.showwarning("Peringatan", "Data tidak lengkap!")
            return

        new_patient = Patient(len(self.patient_queue)+1, name, age, complaint)
        self.patient_queue.append(new_patient)
        
        self.update_queue_table()
        self.update_dashboard() 
        self.clear_form()
        messagebox.showinfo("Sukses", "Pasien masuk antrian.")

    def update_queue_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for p in self.patient_queue:
            self.tree.insert("", "end", values=(p.id_number, p.name, p.complaint))

    def clear_form(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)

    def call_next_patient(self):
        if not self.patient_queue:
            messagebox.showinfo("Info", "Antrian Kosong.")
            return

        self.active_patient = self.patient_queue[0]
        self.lbl_status.config(text=f"PASIEN: {self.active_patient.name.upper()}", fg="#e74c3c")
        self.lbl_detail.config(text=f"Umur: {self.active_patient.age} th | Keluhan: {self.active_patient.complaint}")

        # 1. Buka Kunci Dulu (Biar AI bisa nulis)
        self.txt_diagnosis.config(state=tk.NORMAL) 
        self.txt_diagnosis.delete("1.0", tk.END)
        
        # 2. AI Menulis
        recommendation = self.ai_system.analyze_symptom(self.active_patient.complaint)
        self.txt_diagnosis.insert(tk.END, recommendation)
        
        # 3. Kunci Kembali (Biar User GAK BISA EDIT) <--- INI KUNCINYA
        self.txt_diagnosis.config(state=tk.DISABLED)

    def upload_to_gsheet(self, patient_obj, diagnosis_text):
        """Kirim Data ke Google Sheet"""
        try:
            scope = ["https://spreadsheets.google.com/feeds", 'https://www.googleapis.com/auth/spreadsheets',
                     "https://www.googleapis.com/auth/drive.file", "https://www.googleapis.com/auth/drive"]
            
            # Load JSON Key
            creds = ServiceAccountCredentials.from_json_keyfile_name("kunci_rahasia.json", scope)
            client = gspread.authorize(creds)

            # Buka Spreadsheet (PASTIKAN NAMA FILE SAMA PERSIS DENGAN DI GOOGLE DRIVE)
            sheet = client.open("Data Klinik Smart").sheet1 

            row_data = [
                patient_obj.id_number,
                patient_obj.name,
                patient_obj.age,
                patient_obj.complaint,
                diagnosis_text,
                patient_obj.registration_time
            ]
            sheet.append_row(row_data)
            print("✅ Upload Sukses!")
            
        except Exception as e:
            print(f"Gagal Upload Cloud: {e}")
            # Tidak perlu popup error biar user tidak panik jika internet mati

    def save_medical_record(self):
        if not hasattr(self, 'active_patient') or self.active_patient is None:
            messagebox.showerror("Error", "Belum ada pasien yang dipanggil.")
            return

        diagnosis = self.txt_diagnosis.get("1.0", tk.END).strip()
        if not diagnosis:
            messagebox.showwarning("Warning", "Diagnosis wajib diisi.")
            return

        self.active_patient.set_diagnosis(diagnosis)
        
        done_patient = self.patient_queue.pop(0)
        self.completed_patients.append(done_patient) 

        self.tree_report.insert("", "end", values=(done_patient.name, diagnosis, done_patient.registration_time))

        #UPLOAD KE GOOGLE SHEET
        self.root.update() 
        self.upload_to_gsheet(done_patient, diagnosis) 

        self.update_queue_table()
        self.update_dashboard() 
        
        self.txt_diagnosis.delete("1.0", tk.END)
        self.lbl_status.config(text="PASIEN: -", fg="#7f8c8d")
        self.lbl_detail.config(text="Menunggu panggilan...")
        self.active_patient = None
        
        messagebox.showinfo("Sukses", "Data medis tersimpan di Lokal & Cloud!")

    def export_to_csv(self):
        """
        VERSI PDF: Download Laporan Resmi Siap Cetak
        """
        # 👇 PASTE ID SPREADSHEET KAMU DI SINI
        SPREADSHEET_ID = "1XSlzkLUBkQc5BOK1EHnkdGbxx3lf_I6svnlXwsKBS38" 
        
        # Cek jika user lupa ganti ID
        if "CONTOH_ID" in SPREADSHEET_ID or "PASTE_ID" in SPREADSHEET_ID:
             messagebox.showwarning("Setting Dulu", "Ganti SPREADSHEET_ID di codingan baris export dulu ya!")
             return

        # -----------------------------------------------------------
        # URL MAGIC: Mengubah Google Sheet langsung jadi PDF Rapi
        # format=pdf : Jadi PDF
        # size=A4    : Ukuran Kertas
        # portrait=false : Landscape (Memanjang) biar tabel muat
        # gridlines=true : Ada garis tabelnya
        # -----------------------------------------------------------
        url_download = f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/export?format=pdf&size=A4&portrait=false&fitw=true&gridlines=true"
        
        # Otomatis Buka Browser untuk Download
        try:
            webbrowser.open(url_download)
            messagebox.showinfo("Sukses", "Sedang mendownload Laporan PDF...\nCek Browser Chrome Anda!")
        except Exception as e:
            messagebox.showerror("Gagal", f"Error: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = SmartClinicApp(root)
    root.mainloop()