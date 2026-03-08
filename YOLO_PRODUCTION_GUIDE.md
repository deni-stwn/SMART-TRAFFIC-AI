# Panduan Migrasi Production: Smart Traffic AI (YOLO + MySQL)

Dokumen ini berisi langkah-langkah lengkap untuk melakukan migrasi dari sistem Simulasi Lokal ke sistem Production menggunakan **4 Kamera CCTV Asli**, **Model AI YOLO**, dan **Database MySQL**.

---

## TAHAP 1: PERSIAPAN DATABASE MYSQL

Sebelum menjalankan AI, pastikan rumah penyimpanan datanya sudah siap. Sistem secara otomatis akan membuat tabel `traffic_history`, jadi Anda hanya perlu menyediakan ruang Database kosong.

### 1. Install Driver MySQL Python

Buka terminal/CMD di server/laptop Anda, lalu jalankan:

```bash
pip install mysql-connector-python
```

### 2. Buat Database MySQL

Di _PhpMyAdmin_ atau _MySQL Console_, jalankan sekrip SQL berikut:

```sql
CREATE DATABASE smart_traffic_db;
```

### 3. Konfigurasi Sistem (`config.py`)

Buka file `config.py` yang ada di root direktori proyek Anda, lalu ubah mode database dari SQLITE menjadi MYSQL:

```python
# Ubah nilai DB_MODE
DB_MODE = "MYSQL"

# Sesuaikan dengan kredensial server MySQL Anda
MYSQL_CONFIG = {
    "host": "localhost",      # Masukkan IP Server jika berbeda mesin
    "user": "root",           # Username MySQL Anda
    "password": "",           # Password MySQL Anda
    "database": "smart_traffic_db",
    "port": 3306
}
```

---

## TAHAP 2: INTEGRASI 4 KAMERA & YOLO (`backend/camera_provider.py`)

Tahap ini akan mengubah sumber data Dummy Simulator menjadi mata kamera (OpenCV) dan otak deteksi nyata (YOLO).

### 1. Aktifkan Mode Kamera

Buka kembali file `config.py`, ubah Mode sistem utama di baris teratas:

```python
MODE = "CAMERA"
```

### 2. Import YOLO & Muat Model

Buka file `backend/camera_provider.py`. Tambahkan library yang dibutuhkan dan _Load Model YOLO_ Anda (misalnya `best.pt`) di bagian atas file:

```python
import cv2
import numpy as np
from ultralytics import YOLO  # Sesuaikan jika Anda memakai library YOLO lain

# Load model di luar fungsi agar tidak di-load berulang kali yang memakan RAM
yolo_model = YOLO("best_model_lalu_lintas.pt")
```

### 3. Menarik Feed 4 Kamera Menjadi 1 Layar Grid (`get_camera_frame`)

Cari fungsi `get_camera_frame()` dan ubah logikanya:

```python
def get_camera_frame(vehicles: dict):
    if MODE == "CAMERA":
        # 1. Buka 4 Stream Kamera CCTV (Ganti dengan IP RTSP kamera asli Anda)
        capA = cv2.VideoCapture("rtsp://admin:pass@192.168.1.101/stream")
        capB = cv2.VideoCapture("rtsp://admin:pass@192.168.1.102/stream")
        capC = cv2.VideoCapture("rtsp://admin:pass@192.168.1.103/stream")
        capD = cv2.VideoCapture("rtsp://admin:pass@192.168.1.104/stream")

        # 2. Ambil snapshot frame-nya
        _, frA = capA.read()
        _, frB = capB.read()
        _, frC = capC.read()
        _, frD = capD.read()

        # 3. Release memori pembacaan langsung
        capA.release(); capB.release(); capC.release(); capD.release()

        # 4. Resize agar ringan (Opsional, sangat disarankan! Misal: 400x300)
        frA = cv2.resize(frA, (400, 300))
        frB = cv2.resize(frB, (400, 300))
        frC = cv2.resize(frC, (400, 300))
        frD = cv2.resize(frD, (400, 300))

        # 5. Gabungkan menjadi 1 Grid Layar 2x2 (Total resolusi akhir 800x600)
        top = np.hstack((frA, frC)) # Kamera A & C
        bot = np.hstack((frB, frD)) # Kamera B & D
        combined_grid = np.vstack((top, bot))

        # Kembalikan fotonya ke Backend/Web
        combined_rgb = cv2.cvtColor(combined_grid, cv2.COLOR_BGR2RGB)
        return Image.fromarray(combined_rgb)
```

### 4. Hitung Mobil Menggunakan YOLO (`detect_vehicles`)

Di file yang sama, cari fungsi `detect_vehicles()` dan buat logika _Bounding Box_ zona pengamatannya.

```python
def detect_vehicles(frame) -> dict:
    if MODE == "CAMERA":
        # Konversi gambar web kembali menjadi format matriks yang dipahami OpenCV
        img_cv2 = cv2.cvtColor(np.array(frame), cv2.COLOR_RGB2BGR)

        # Suruh YOLO memprediksi
        results = yolo_model(img_cv2)

        # Format keluaran yang wajib dikirim ke Traffic Engine
        counts = {"A": 0, "B": 0, "C": 0, "D": 0}

        # Untuk menggambar kotak ke layar Dashboard Web:
        from PIL import ImageDraw
        draw = ImageDraw.Draw(frame)

        for r in results:
            for box in r.boxes:
                # Dapatkan koordinat deteksi (Misalnya model mendeteksi 1 mobil)
                x1, y1, x2, y2 = box.xyxy[0]
                pusat_mobil_X = (x1 + x2) / 2
                pusat_mobil_Y = (y1 + y2) / 2

                # --- MEMBAGI LOGIKA WILAYAH KAMERA DALAM GRID ---
                # Ingat, layar grid kita berukuran 800x600 (Titik tengah di x=400, y=300)

                if pusat_mobil_X < 400 and pusat_mobil_Y < 300:
                    counts["A"] += 1   # Kiri Atas (Kamera A / Utara)
                    draw.rectangle([x1, y1, x2, y2], outline="cyan", width=3)

                elif pusat_mobil_X >= 400 and pusat_mobil_Y < 300:
                    counts["C"] += 1   # Kanan Atas (Kamera C / Selatan)
                    draw.rectangle([x1, y1, x2, y2], outline="yellow", width=3)

                elif pusat_mobil_X < 400 and pusat_mobil_Y >= 300:
                    counts["B"] += 1   # Kiri Bawah (Kamera B / Barat)
                    draw.rectangle([x1, y1, x2, y2], outline="purple", width=3)

                else:
                    counts["D"] += 1   # Kanan Bawah (Kamera D / Timur)
                    draw.rectangle([x1, y1, x2, y2], outline="red", width=3)

        return counts
```

### 5. Simpan Hasil Jepretan ke Disk (`save_snapshot`)

Di fungsi `save_snapshot()`, atur agar OpenCV bisa menyimpan foto grid tersebut:

```python
def save_snapshot(frame: Image.Image, timestamp: str) -> str:
    filename = f"snap_{timestamp.replace(':', '').replace('-', '').replace('T', '_').split('.')[0]}.png"
    filepath = os.path.join(SNAPSHOT_DIR, filename)

    if MODE == "CAMERA":
        img_np = cv2.cvtColor(np.array(frame), cv2.COLOR_RGB2BGR)
        cv2.imwrite(filepath, img_np)
    else:
        frame.save(filepath)

    return f"/snapshots/{filename}"
```

---

## TAHAP 3: MENGAITKAN YOLO KE MESIN AI KEPUTUSAN (`main.py`)

Tahap terakhir: Kita beri tahu mesin algoritma Lampu Lalu Lintas untuk tidak lagi mendengarkan _slider/input_ Simulator, melainkan langsung bertanya pada Sistem Kamera YOLO yang baru saja Anda buat di atas.

1. Buka file **`main.py`**
2. Cari fungsi **`traffic_loop()`** di baris sekitar 57 ke bawah.
3. Anda akan menemukan dua baris kode ini (`vehicles = data_provider.get_vehicle_counts()`) yang terletak di:
   - Pembagian Waktu Kuning (Bagian penyimpanan Snapshot, sekitar `line 70`)
   - Algoritma Penghitung Lampu Hijau (Di bawah `if traffic_state.green_time_remaining...`, sekitar `line 90`).

Ubah **kedua tempat** tersebut menjadi seperti berikut:

```python
        # -- SEBELUMNYA --
        # vehicles = data_provider.get_vehicle_counts()

        # -- GANTI MENJADI --
        # Ambil gambar Kamera
        frame = get_camera_frame({})

        # Minta YOLO Menghitung Angkanya
        vehicles_yolo = detect_vehicles(frame)

        # Lalu beri instruksikan mesin lalu lintas untuk memakai angka YOLO
        traffic_state.update_vehicles(vehicles_yolo)
        # decision = decide_phase(vehicles_yolo) # (Gunakan ini khusus pada area Logika Lampu Hijau line 90)
```

**Selesai!**
Jalankan `python3 main.py` dan seluruh sistem Dashboard CCTV, hitungan durasi otomatis AI Traffic, serta penyimpanan Riwayat Snapshot Database MySQL akan berjalan mengambil dari dunia nyata.
