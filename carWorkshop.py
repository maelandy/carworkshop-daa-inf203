# ==========================================
# SMARTQUEUE: CAR WORKSHOP SERVICE SYSTEM
# Python Implementation for DAA Project
# ==========================================

# 1. Dataset Minimum Antrean Servis Bengkel
# Format: [Service ID, Car Plate, Category/Issue, Priority, Est_Duration_Hours, Submission Time, Status]
workshop_queue = [
    ["SRV001", "B1111AA", "Periodic Maintenance", "Low", 1.0, "08:00", "Open"],
    ["SRV002", "B2222BB", "Complaint: Setir Bergetar", "High", 0.5, "08:15", "Open"],
    ["SRV003", "B3333CC", "Tune Up Mesin", "Medium", 2.0, "08:30", "Open"],
    ["SRV004", "B4444DD", "Complaint: Overhaul Mesin", "High", 5.0, "08:45", "Open"],
    ["SRV005", "D5555EE", "AC Service", "Medium", 1.5, "09:00", "Open"],
    ["SRV006", "D6666FF", "Ganti Oli & Filter", "Low", 0.75, "09:15", "Open"],
    ["SRV007", "F7777GG", "Complaint: Rem Berdecit", "High", 0.5, "09:30", "Open"],
    ["SRV008", "F8888HH", "Diagnostic Elektrikal", "Medium", 1.0, "09:45", "Open"]
]

# 2. Algoritma Pencarian Berdasarkan Service ID (Linear Search)
def search_service_request(target_id, data_list):
    operations_count = 0  # Penghitung operasi dasar (untuk analisis Big-O)
    
    for record in data_list:
        operations_count += 1
        if record[0] == target_id:
            print(f"[SEARCH] Data ditemukan dalam {operations_count} langkah iterasi.")
            return record
            
    print(f"[SEARCH] Data dengan ID {target_id} tidak ditemukan setelah {operations_count} pemeriksaan.")
    return None

# 3. Logika Pengurutan & Penjadwalan Berdasarkan Prioritas & Durasi
def process_workshop_schedule(data_list):
    """
    Aturan Penjadwalan (Mempertimbangkan 3 Mekanik & Slot Aktif):
    - Komplain Cepat (High Priority & Durasi <= 1 Jam) diutamakan paling atas.
    - Komplain Berat/Lama (High Priority & Durasi > 1 Jam) dijadwalkan secara khusus.
    - Diikuti oleh Medium dan Low berdasarkan waktu kedatangan.
    """
    def sorting_logic(item):
        priority = item[3]
        duration = item[4]
        time = item[5]
        
        # Penentuan bobot prioritas kustom
        if priority == "High" and duration <= 1.0:
            weight = 1  # Prioritas Utama: Komplain Cepat
        elif priority == "High" and duration > 1.0:
            weight = 2  # Prioritas Kedua: Komplain Berat (Perlu slot khusus)
        elif priority == "Medium":
            weight = 3  # Prioritas Ketiga
        else:
            weight = 4  # Prioritas Terakhir (Low)
            
        return (weight, duration, time)

    # Menyalin data agar data asli tidak berubah saat di-sort
    sorted_queue = sorted(data_list, key=sorting_logic)
    return sorted_queue

# ==========================================
# PENGUJIAN PROGRAM (TESTING & EXECUTION)
# ==========================================

print("=== 1. PENGUJIAN PENCARIAN DATA (SEARCHING) ===")
target = "SRV003"
result = search_service_request(target, workshop_queue)
print(f"Hasil Pencarian ({target}):", result)

print("\n=== 2. SIMULASI PENJADWALAN BENGKEL (3 MEKANIK & SLOT AKTIF) ===")
scheduled_queue = process_workshop_schedule(workshop_queue)

for idx, req in enumerate(scheduled_queue, 1):
    # Kapasitas slot aktif bengkel dibatasi 3 mekanik pertama
    if idx <= 3:
        slot_status = ">>> MASUK SLOT AKTIF (Dikerjakan Mekanik)"
    else:
        slot_status = "--- Menunggu Antrean / Waiting Bay"
        
    print(f"Urutan {idx}: ID [{req[0]}] | Plat: {req[1]} | Kasus: {req[2]} | Prioritas: {req[3]} | Durasi: {req[4]} jam | Masuk: {req[5]} {slot_status}")