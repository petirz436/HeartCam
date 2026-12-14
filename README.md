# HeartCam: Estimasi Detak Jantung Tanpa Sentuh dari Video Wajah Menggunakan rPPG Berbasis OpenCV

Proyek Computer Vision untuk mengestimasi detak jantung (BPM) secara non-kontak dari video wajah (webcam maupun dataset video) menggunakan teknik **Remote Photoplethysmography (rPPG)** berbasis **OpenCV**.

---

## Ringkasan Proyek

| Aspek | Detail |
| :--- | :--- |
| **Topik** | Remote Photoplethysmography (rPPG) |
| **Judul** | HeartCam: Estimasi Detak Jantung Tanpa Sentuh dari Video Wajah Menggunakan rPPG Berbasis OpenCV |
| **Pendekatan** | Ekstraksi sinyal warna kulit pada ROI wajah (dahi/pipi), pemrosesan sinyal (Bandpass Filter & FFT), serta perbandingan 3 metode klasik (**Green**, **CHROM**, **POS**) |
| **Validasi** | Dataset **UBFC-rPPG** |
| **Target Output** | Estimasi BPM yang tahan terhadap perubahan cahaya, ringan dijalankan di laptop standar, dan dapat didemokan secara *real-time* via webcam |

---

## Struktur Workspace

```text
proyek_comvis/
├── .venv/                  # Python virtual environment
├── models/                 # Model OpenCV DNN YuNet (face_detection_yunet_2023mar.onnx)
├── src/                    # Source code pipeline rPPG
│   ├── __init__.py
│   ├── face_roi.py         # Deteksi wajah (OpenCV DNN YuNet) & ekstraksi ROI (dahi + pipi)
│   ├── signal_processing.py# Detrending, Butterworth Bandpass Filter (0.7–4.0 Hz), FFT -> BPM
│   ├── rppg_methods.py     # Ekstraksi sinyal rPPG (Green, CHROM, POS)
│   ├── evaluate.py         # Evaluasi kuantitatif (UBFC-rPPG, Custom Oximeter CSV, Synthetic) & generator grafik
│   └── main_demo.py        # Demo webcam real-time & file video (smoothing BPM, live waveform, switch 1/2/3/4)
├── outputs/                # Hasil snapshot ROI, grafik analisis sinyal, dan grafik evaluasi (outputs/evaluation/)
├── journal/                # Kumpulan paper/jurnal referensi rPPG (4 PDF)
├── spesifikasi/            # Spesifikasi topik, judul, dan keterangan proyek
├── requirements.txt        # Daftar dependensi Python
├── README.md               # Dokumentasi utama proyek
├── progresion.md           # Catatan progres & log pembaruan proyek
└── working_path.md         # Panduan langkah pengerjaan (step-by-step) & target presentasi
```

### Referensi Jurnal (`journal/`)

1. `Design, Implementation and Evaluation of a Real-Time Remote Photoplethysmography (rPPG) Acquisition System for Non-Invasive Vital Sign Monitoring.pdf`
2. `DETEKSI DETAK JANTUNG MENGGUNAKAN REMOTE PHOTOPLETHYSMOGRAPH DENGAN PERUBAHAN JARAK DAN JENIS KAMERA SECARA DINAMIS.pdf`
3. `Remote photoplethysmography (rPPG) in the wild: Remote heart rate imaging via online webcams.pdf`
4. `Sistem Pengukuran Detak Jantung Berbasis Visual Menggunakan Plane Orthogonal to Skin dan Peak Detection.pdf`

---

## Rencana Arsitektur & Pipeline

1. **Deteksi Wajah & ROI**: Mendeteksi wajah dan mengambil area kulit (dahi/pipi) menggunakan OpenCV.
2. **Ekstraksi Sinyal rPPG (3 Metode Klasik)**:
   - **Green**: Mengambil kanal hijau rata-rata dari ROI.
   - **CHROM** (*Chrominance-based*): Mengurangi artefak gerakan dan perubahan pencahayaan menggunakan proyeksi krominans.
   - **POS** (*Plane-Orthogonal-to-Skin*): Memproyeksikan sinyal RGB ke bidang ortogonal terhadap warna kulit untuk ketahanan terhadap iluminasi/gerakan.
3. **Pemrosesan Sinyal**:
   - *Detrending* / normalisasi sinyal temporal.
   - **Bandpass Filter** pada rentang frekuensi fisiologis detak jantung manusia (umumnya ~0.7–4.0 Hz atau ~42–240 BPM).
   - **FFT** (*Fast Fourier Transform*) untuk menentukan frekuensi dominan dan mengonversinya menjadi nilai BPM.
4. **Validasi & Demo**:
   - Evaluasi akurasi (misalnya MAE, RMSE, korelasi) terhadap *ground truth* dataset **UBFC-rPPG**.
   - Demo *real-time* menggunakan webcam dengan tampilan ROI, sinyal rPPG, dan estimasi BPM.

---

## Cara Menjalankan Demo (Webcam Laptop & Video Lain)

```bash
source .venv/bin/activate

# 1. Webcam laptop (kamera default index 0) — 3 metode sekaligus + Live Waveform HUD
python -m src.main_demo --source 0 --method all

# 2. Webcam laptop dengan 1 metode spesifik (green / chrom / pos)
python -m src.main_demo --source 0 --method pos

# 3. Webcam eksternal (jika kamera bawaan = 0, kamera USB biasanya = 1 atau 2)
python -m src.main_demo --source 1 --method all

# 4. Webcam laptop dengan batas waktu otomatis (contoh 20 detik, lalu simpan grafik)
python -m src.main_demo --source 0 --method all --duration 20

# 5. File video lain (.mp4 / .avi / .mkv) dengan preview window
python -m src.main_demo --source path/to/video.mp4 --method all

# 6. File video lain tanpa menampilkan window (headless, langsung simpan grafik ke outputs/)
python -m src.main_demo --source path/to/video.mp4 --method all --no-display
```

Kontrol keyboard saat window berjalan:
- `1` = Green, `2` = CHROM, `3` = POS, `4` = All (3 metode sekaligus)
- `s` = simpan snapshot ROI & grafik analisis ke `outputs/`
- `q` = keluar (otomatis menyimpan hasil terakhir)

### Evaluasi Video Uji Mandiri + Pulse Oximeter (`data/custom/`)
Taruh file video (`.mp4`/`.avi`) dan isi `data/custom/labels.csv` (`video,bpm_oximeter,scenario`), lalu jalankan:
```bash
# Dengan preview window deteksi wajah & ROI:
python -m src.evaluate --mode custom --data-dir data/custom --labels data/custom/labels.csv --show

# Tanpa menampilkan window (headless):
python -m src.evaluate --mode custom --data-dir data/custom --labels data/custom/labels.csv
```

## Cara Menjalankan Evaluasi & Preview UBFC-rPPG (Step 6)

Script `src/evaluate.py` mendukung format **UBFC-1 (`gtdump.xmp`)**, **UBFC-2 (`ground_truth.txt`)**, dan **uji mandiri oximeter (`labels.csv`)**, serta otomatis menghasilkan grafik PNG (`*_metrics_bar.png`, `*_scatter.png`, `*_per_sample.png`, `ubfc_roi_check_*.png`) dan tabel CSV di `outputs/evaluation/`:

```bash
source .venv/bin/activate

# 1. Evaluasi UBFC-rPPG dengan preview window (lihat kotak deteksi wajah & ROI)
python -m src.evaluate --mode ubfc --data-dir data/UBFC-rPPG --show

# 2. Putar video UBFC-rPPG di demo interaktif (Live BPM Green/CHROM/POS + Waveform HUD)
python -m src.main_demo --source data/UBFC-rPPG/vid.avi --method all

# 3. Evaluasi UBFC-rPPG cepat tanpa menampilkan window (headless)
python -m src.evaluate --mode ubfc --data-dir data/UBFC-rPPG

# (Opsional) Demo video tanpa menampilkan window:
python -m src.main_demo --source data/UBFC-rPPG/vid.avi --method all --no-display

# (Opsional) Uji mandiri dengan video webcam + CSV pembanding pulse oximeter
# Format labels.csv: video,bpm_oximeter,scenario
python -m src.evaluate --mode custom --data-dir data/custom --labels data/custom/labels.csv
```

### Hasil Evaluasi Riil UBFC-rPPG (17 Window, `0–42s`)

| Metode | MAE (BPM) ↓ | RMSE (BPM) ↓ | Akurasi (%) ↑ |
| :--- | :---: | :---: | :---: |
| **GREEN** | 7.25 | 14.74 | 90.03% |
| **CHROM** | 2.69 | 4.01 | 96.32% |
| **POS** | **2.61** | **3.96** | **96.42%** |

---

## Status Saat Ini

- [x] Inisialisasi workspace dan pengumpulan jurnal referensi (`journal/`)
- [x] Penetapan spesifikasi proyek (`spesifikasi/topik | judul | keterangan.png`)
- [x] Pembuatan `README.md`, `progresion.md`, dan `working_path.md`
- [x] Instalasi dependensi Python di `.venv` (`opencv-python`, `numpy`, `scipy`, `matplotlib`) & `requirements.txt`
- [x] Deteksi wajah (OpenCV DNN YuNet) & ekstraksi ROI dahi + pipi (`src/face_roi.py`)
- [x] Signal processing (Bandpass Filter & FFT) + implementasi 3 metode klasik: **Green**, **CHROM**, dan **POS** (`src/signal_processing.py`, `src/rppg_methods.py`)
- [x] Mode demo *real-time* komparatif 3 metode dengan BPM smoothing, *live waveform HUD*, dan switch tombol `1/2/3/4` (`src/main_demo.py`)
- [x] Script evaluasi & generator grafik MAE/RMSE/Pearson $r$ (`src/evaluate.py`) terverifikasi pada benchmark sintetis; siap dijalankan pada dataset **UBFC-rPPG** / video uji oximeter di `data/`

Lihat [progresion.md](progresion.md) untuk rincian progres per sesi.

