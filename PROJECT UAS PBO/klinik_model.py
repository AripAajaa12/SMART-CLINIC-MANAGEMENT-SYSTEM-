import datetime
import wikipedia
import re  # 🆕 Tambahan: Alat pembersih teks

# ==========================================
# PARENT & CHILD CLASSES
# ==========================================

class Person:
    def __init__(self, id_number, name, age):
        self.id_number = id_number
        self.name = name
        self.age = age

    def get_role(self):
        return "General Person"

class Doctor(Person):
    def __init__(self, id_number, name, age, specialty):
        super().__init__(id_number, name, age)
        self.specialty = specialty

    def get_role(self):
        return f"Dokter {self.specialty}"

class Patient(Person):
    def __init__(self, id_number, name, age, complaint):
        super().__init__(id_number, name, age)
        self.complaint = complaint
        self.__diagnosis = None 
        self.registration_time = datetime.datetime.now().strftime("%H:%M:%S")

    def set_diagnosis(self, diagnosis):
        self.__diagnosis = diagnosis

    def get_diagnosis(self):
        return self.__diagnosis if self.__diagnosis else "Belum diperiksa"

    def get_role(self):
        return "Pasien"

# ==========================================
# 🤖 AI SYSTEM (UPGRADED VERSION)
# ==========================================

class MedicalAI:
    def __init__(self):
        try:
            wikipedia.set_lang("id")
        except:
            pass

        self.local_knowledge = {
            "pinggang": {"diag": "Low Back Pain", "obat": "Paracetamol, Koyo", "tips": "Hindari beban berat."},
            "pusing": {"diag": "Cephalgia", "obat": "Paracetamol, Antimo", "tips": "Istirahat di ruang gelap."},
            "demam": {"diag": "Febris", "obat": "Paracetamol, Vit C", "tips": "Kompres hangat."},
            "flu": {"diag": "Influenza", "obat": "Pseudoephedrine", "tips": "Minum air hangat."},
            "gigi": {"diag": "Pulpitis", "obat": "Asam Mefenamat", "tips": "Kumur air garam."}
        }

    def analyze_symptom(self, complaint):
        # 1. BERSIHKAN KATA KUNCI (Hapus tulisan dalam kurung)
        # Contoh: "Progeria (Penuaan Dini)" -> Jadi "Progeria"
        clean_complaint = re.sub(r'\([^)]*\)', '', complaint).strip()
        
        # 2. Cek Lokal
        for keyword, data in self.local_knowledge.items():
            if keyword in clean_complaint.lower():
                return (f"[AI DIAGNOSIS - LOKAL]\nSuspect: {data['diag']}\n\n[RESEP OBAT]\n- {data['obat']}\n\n[SARAN]\n{data['tips']}")

        # 3. Cari di Internet dengan kata kunci yang sudah bersih
        return self.search_internet(clean_complaint)

    def search_internet(self, query):
        try:
            # Cari judul halaman Wikipedia
            search_results = wikipedia.search(query)
            if not search_results:
                return f"Maaf, AI tidak menemukan info tentang '{query}' di Wikipedia."

            top_result = search_results[0]
            summary = wikipedia.summary(top_result, sentences=3)
            page = wikipedia.page(top_result)
            
            return (f"[AI DIAGNOSIS - INTERNET 🌐]\n"
                    f"Topik: {top_result.upper()}\n"
                    f"----------------------------------------\n"
                    f"{summary}\n\n"
                    f"[SUMBER] {page.url}\n\n"
                    f"⚠️ KONSULTASIKAN KE DOKTER SPESIALIS.")

        except Exception as e:
            return f"Gagal searching: {e}"