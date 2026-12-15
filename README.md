# Laporan Proyek Fisika Terapan — Topik 2B: Gerak Jatuh Bola dalam Fluida Kental (Versi Gabungan Lengkap)

**Kelompok:**
1. Mukhamad Miftahur Rizqi Kurniawan (NRP: `2042261003`)
2. Achmad Farel (NRP: `2042261136`)

**Institusi:** Departemen Teknik Instrumentasi, Fakultas Vokasi, Institut Teknologi Sepuluh Nopember (ITS)  
**Dosen Pengampu:** Bapak Ahmad Radhy  

---

## 1. Struktur Berkas Paket Kumpul (Kriteria C & G)
```text
02_mekanika_fluida_bola_jatuh/
├── README.md                                  # Panduan keterulangan hasil (file ini)
├── simulasi_fluida_bola.py                    # Program Python 3 CLI (Stokes, Kuadratik, White, Added Mass)
├── buat_simulink_fluida.m                     # Skrip MATLAB pembangkit model Simulink & data ode45
├── model_fluida_oli_white.slx                 # Model diagram blok MATLAB/Simulink (ode45)
├── plot_fluida_rubrik.gp                      # Skrip Gnuplot 6.0 (render 7 grafik & diagram Bahasa Indonesia)
├── data/                                      # Dihasilkan otomatis saat program dijalankan
│   ├── fluida_perbandingan_fluida.dat         # Eksperimen Parameter 1: 3 Fluida (Gliserin, Oli, Air)
│   ├── fluida_variasi_radius.dat              # Eksperimen Parameter 2: 3 Jari-jari Bola (1, 3, 5 mm)
│   ├── fluida_perbandingan_model_oli.dat      # Perbandingan Stokes, Kuadratik, White, & Added Mass (Cam=0.5)
│   ├── fluida_simulink_ode45.dat              # Keluaran validasi silang MATLAB/Simulink (ode45)
│   ├── fluida_posisi_reynolds.dat             # Evolusi Re(t) dan kedalaman jatuh y(t)
│   ├── fluida_error_konvergensi.dat           # Uji konvergensi galat Euler O(dt) vs RK4 O(dt^4)
│   └── ringkasan_fluida.json                  # Ringkasan metrik kuantitatif & uji konsistensi fisis
├── latex/                                     # Sumber Laporan Overleaf LaTeX + 8 gambar (.png)
├── presentasi_latex/                          # Sumber Presentasi LaTeX Beamer (16:9) + 8 gambar (.png)
├── laporan_2_mekanika_fluida_overleaf.zip     # Paket Laporan siap unggah langsung ke Overleaf
├── presentasi_2_mekanika_fluida_overleaf.zip  # Paket Presentasi Beamer siap unggah ke Overleaf
├── Laporan_2_Mekanika_Fluida_Bola_Jatuh.docx  # Laporan resmi Microsoft Word (Rubrik A-H gabungan)
├── Laporan_2_Mekanika_Fluida_Bola_Jatuh.pdf   # Laporan PDF terverifikasi visual siap kumpul
├── Presentasi_2_Mekanika_Fluida_Bola_Jatuh.pptx # Slide Presentasi 16:9 PowerPoint (12 slide)
└── Presentasi_2_Mekanika_Fluida_Bola_Jatuh.pdf  # Slide Presentasi PDF siap tampil & kumpul
```

## 2. Prasyarat
* **Python 3.8+** (hanya menggunakan pustaka standar: `argparse`, `json`, `math`, `os` — tanpa `pip install`).
* **Gnuplot 5.4 / 6.0+** (untuk merender ulang grafik `.png`).
* **MATLAB/Simulink** (opsional, untuk membuka/menjalankan ulang `buat_simulink_fluida.m` dan `model_fluida_oli_white.slx`).

## 3. Cara Menjalankan dari Awal (Reproduksibilitas)
Jalankan dari dalam folder `02_mekanika_fluida_bola_jatuh`:

```bash
python simulasi_fluida_bola.py
gnuplot plot_fluida_rubrik.gp
```

Untuk meregenerasi validasi MATLAB/Simulink (`ode45`) dan diagram blok:
```bash
matlab -batch "buat_simulink_fluida"
```

## 4. Cara Mengubah Parameter (Demo Kriteria C & H)
Parameter bola, koefisien *added mass*, dan langkah integrasi dapat diubah langsung dari baris perintah tanpa mengubah kode:

```bash
# Contoh 1: Menguji bola aluminium (rho = 2700 kg/m^3) berjari-jari 2.0 mm dengan added mass
python simulasi_fluida_bola.py --radius-mm 2.0 --rho-bola 2700 --cam 0.5

# Contoh 2: Memperpanjang waktu simulasi dan memperhalus langkah waktu
python simulasi_fluida_bola.py --tmax 0.80 --dt 0.0002

# Contoh 3: Melihat seluruh opsi parameter
python simulasi_fluida_bola.py --help
```

## 5. Verifikasi Keluaran Otomatis (Kriteria D)
Setiap kali dijalankan, program secara otomatis melakukan:
1. Perbandingan terhadap **solusi analitik Hukum Stokes** dan **Drag Kuadratik Newton** ($C_d = 0{,}47$), serta evaluasi efek **gaya massa tambahan (*added mass*, $C_{\text{am}} = 0{,}5$)**.
2. **Uji konvergensi** Euler orde-1 vs RK4 orde-4 pada 7 variasi langkah waktu (`dt = 0.02` hingga `0.0002 s`).
3. **Uji konsistensi fisis**: residu keseimbangan gaya tunak $|F_g - F_b - F_d|/(F_g - F_b)$, limit asimtotik $Re \to 0$ korelasi White terhadap Hukum Stokes, invariansi $v_t$ terhadap *added mass*, dan monotonisitas profil $v(t)$.
4. **Validasi silang MATLAB/Simulink (`ode45`)** melalui `buat_simulink_fluida.m` (`model_fluida_oli_white.slx`).
