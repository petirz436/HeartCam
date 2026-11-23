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
│   ├── rppg_methods.py     # Ekstraksi sinyal rPPG (Green baseline; CHROM & POS di Step 5)
│   └── main_demo.py        # Demo webcam real-time & file video + plot matplotlib
├── outputs/                # Hasil snapshot ROI & grafik analisis (PNG)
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

## Cara Menjalankan Demo (Step 1–4)

```bash
source .venv/bin/activate
# Mode webcam (default kamera 0)
python -m src.main_demo --source 0

# Mode file video
python -m src.main_demo --source path/to/video.mp4
```

Tekan `s` saat window berjalan untuk menyimpan snapshot ROI dan grafik analisis (`outputs/rppg_green_analysis.png`), atau `q` untuk keluar (otomatis menyimpan grafik jika sinyal sudah terkumpul).

---

## Status Saat Ini

- [x] Inisialisasi workspace dan pengumpulan jurnal referensi (`journal/`)
- [x] Penetapan spesifikasi proyek (`spesifikasi/topik | judul | keterangan.png`)
- [x] Pembuatan `README.md`, `progresion.md`, dan `working_path.md`
- [x] Instalasi dependensi Python di `.venv` (`opencv-python`, `numpy`, `scipy`, `matplotlib`) & `requirements.txt`
- [x] Deteksi wajah (OpenCV DNN) & ekstraksi ROI dahi + pipi (`src/face_roi.py`)
- [x] Signal processing (Bandpass Filter & FFT) + baseline metode **Green** (`src/signal_processing.py`, `src/rppg_methods.py`, `src/main_demo.py`)
- [ ] Implementasi metode **CHROM** dan **POS**
- [ ] Validasi pada dataset UBFC-rPPG
- [ ] Demo *real-time* komparatif 3 metode

Lihat [progresion.md](progresion.md) untuk rincian progres per sesi.

