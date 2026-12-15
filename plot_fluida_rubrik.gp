# ==============================================================================
# Skrip Gnuplot Lengkap (Bahasa Indonesia) — Topik 2B: Gerak Jatuh Bola
# Jalankan dari dalam folder 02_mekanika_fluida_bola_jatuh/:
#     gnuplot plot_fluida_rubrik.gp
# ==============================================================================
set encoding utf8
set datafile missing "?"

set terminal pngcairo size 1000,650 enhanced font "Arial,12" lw 2
set style line 101 lc rgb "#cccccc" lt 1 lw 1
set grid back ls 101
set border 3 back lw 1.5 lc rgb "#333333"
set tics nomirror out scale 0.75

set style line 1 lc rgb "#1f77b4" lw 2.6 dt 1 pt 7 ps 0.9
set style line 2 lc rgb "#ff7f0e" lw 2.6 dt 2 pt 5 ps 0.9
set style line 3 lc rgb "#d62728" lw 2.8 dt 1 pt 7 ps 1.0
set style line 4 lc rgb "#2ca02c" lw 2.2 dt 4 pt 6 ps 1.0

# 1. Eksperimen Parameter 1: v(t) pada 3 Fluida (r = 3 mm)
set output "latex/figures/fig5_fluida_v_t.png"
set title "Eksperimen Parameter 1: Kecepatan Jatuh Bola Baja (r = 3 mm) pada 3 Fluida" font "Arial Bold,13"
set xlabel "Waktu, t (s)" font "Arial,12"
set ylabel "Kecepatan Jatuh, v (m/s)" font "Arial,12"
set xrange [0:0.50]
set yrange [0:1.20]
set key center right box opaque spacing 1.2 font "Arial,10"
plot "data/fluida_perbandingan_fluida.dat" u 1:4 w l ls 1 title "Air (v_t = 1.061 m/s, Re = 6338)", \
     "" u 1:3 w l ls 2 title "Oli SAE 30 (v_t = 0.311 m/s, Re = 5.72)", \
     "" u 1:2 w l ls 3 title "Gliserin (v_t = 0.085 m/s, Re = 0.46)"

# 2. Eksperimen Parameter 2: Variasi Jari-jari Bola r (1, 3, 5 mm) pada Oli SAE 30
set output "latex/figures/fig9_fluida_variasi_r.png"
set title "Eksperimen Parameter 2: Pengaruh Jari-jari Bola r pada Oli SAE 30 (White RK4)" font "Arial Bold,13"
set xlabel "Waktu, t (s)" font "Arial,12"
set ylabel "Kecepatan Jatuh, v (m/s)" font "Arial,12"
set xrange [0:0.35]
set yrange [0:0.70]
set key at graph 0.98, 0.36 right box opaque spacing 1.2 font "Arial,10"
plot "data/fluida_variasi_radius.dat" u 1:4 w l ls 1 title "r = 5.0 mm (v_t = 0.601 m/s, Re = 18.43, Dev. Stokes 117.8%)", \
     "" u 1:3 w l ls 2 title "r = 3.0 mm (v_t = 0.311 m/s, Re = 5.72, Dev. Stokes 51.7%)", \
     "" u 1:2 w l ls 3 title "r = 1.0 mm (v_t = 0.050 m/s, Re = 0.31, Dev. Stokes 5.4%)"

# 3. Perbandingan 3 Model Drag + Added Mass (Cam=0.5) + Validasi MATLAB/Simulink (ode45)
set output "latex/figures/fig6_fluida_model_oli.png"
set title "Perbandingan Model Drag, Added Mass, dan Validasi Simulink (Oli SAE 30)" font "Arial Bold,13"
set xlabel "Waktu, t (s)" font "Arial,12"
set ylabel "Kecepatan Jatuh, v (m/s)" font "Arial,12"
set xrange [0:0.30]
set yrange [0:1.25]
set key default
set key top left box opaque spacing 1.15 font "Arial,9.5"
plot "data/fluida_perbandingan_model_oli.dat" u 1:3 w l ls 2 title "Drag Kuadratik C_d = 0.47 (Analitik, v_t = 1.143 m/s)", \
     "" u 1:2 w l ls 1 title "Hukum Stokes (Analitik, v_t = 0.471 m/s)", \
     "" u 1:4 w l ls 3 title "Model White - Python RK4 (v_t = 0.311 m/s)", \
     "" u 1:6 w l lc rgb "#7b2cbf" lw 2.2 dt 4 title "Model White + Added Mass (C_{am} = 0.5, RK4)", \
     "data/fluida_simulink_ode45.dat" u 1:2 w p ls 4 pt 6 ps 1.25 title "Validasi MATLAB/Simulink (ode45)"

# 4. Evolusi Bilangan Reynolds Re(t) vs Batas Stokes
set output "latex/figures/fig7_fluida_reynolds.png"
set title "Evolusi Bilangan Reynolds Re(t) dan Batas Validitas Hukum Stokes (Re = 1)" font "Arial Bold,13"
set xlabel "Waktu, t (s)" font "Arial,12"
set ylabel "Bilangan Reynolds, Re (skala log)" font "Arial,12"
set logscale y
set format y "10^{%L}"
set xrange [0:0.50]
set yrange [0.05:20000]
set key bottom right box opaque spacing 1.2 font "Arial,10"
set arrow 1 from 0,1 to 0.50,1 nohead lc rgb "#555555" lw 1.8 dt 3
set label 1 "Batas Hukum Stokes (Re = 1)" at 0.015, 1.45 font "Arial,10" tc rgb "#444444"
plot "data/fluida_posisi_reynolds.dat" u 1:4 w l ls 1 title "Air (Rezim Newton / Turbulen)", \
     "" u 1:3 w l ls 2 title "Oli SAE 30 (Rezim Transisi)", \
     "" u 1:2 w l ls 3 title "Gliserin (Rezim Stokes / Laminar)"

unset arrow 1
unset label 1
unset logscale y
set format y "%g"

# 5. Konvergensi Galat Euler vs RK4
set output "latex/figures/fig8_fluida_error.png"
set title "Analisis Konvergensi Galat Numerik: Euler vs RK4 (Topik 2B - Oli SAE 30)" font "Arial Bold,13"
set xlabel "Ukuran Langkah Waktu, {/Symbol D}t (s)" font "Arial,12"
set ylabel "Galat Relatif Maksimum (%)" font "Arial,12"
set logscale xy
set format x "10^{%L}"
set format y "10^{%L}"
set xtics 10
set mxtics 10
set autoscale y
set xrange [0.0001:0.04]
set key bottom right box opaque spacing 1.2 font "Arial,10"
plot "data/fluida_error_konvergensi.dat" u 1:2 w lp ls 3 title "Metode Euler - O({/Symbol D}t)", \
     "" u 1:3 w lp ls 1 title "Metode RK4 - O({/Symbol D}t^4)"

# 6. Diagram Skema Fisis Bersumbu (+y ke bawah, y=0 di permukaan) & Alur Kerja
reset
set encoding utf8
set terminal pngcairo size 1350,520 enhanced font "Arial,13" lw 2
set output "latex/figures/skema_fluida_id.png"
set multiplot layout 1,2 margins 0.03,0.97,0.06,0.90 spacing 0.06,0.0
unset border
unset tics
unset key
unset title
unset xlabel
unset ylabel
unset grid

set xrange [-2.85:2.55]
set yrange [-2.10:2.20]
set size ratio -1
set label 1 "(a) Diagram Benda Bebas dan Sumbu Vertikal (+y)" at -0.10, 2.04 center font "Arial Bold,13" tc rgb "#111111"

set object 1 rect from -1.20,-1.45 to 1.20,1.35 fc rgb "#e3f2fd" fillstyle solid 1.0 border lc rgb "#2e86c1" lw 1.5 back
set arrow 1 from -1.20,1.55 to -1.20,-1.45 nohead lc rgb "#222222" lw 2.8 front
set arrow 2 from -1.20,-1.45 to 1.20,-1.45 nohead lc rgb "#222222" lw 2.8 front
set arrow 3 from 1.20,-1.45 to 1.20,1.55 nohead lc rgb "#222222" lw 2.8 front
set arrow 4 from -1.20,1.35 to 1.20,1.35 nohead lc rgb "#1b4f72" lw 2.0 front

# Bola baja
set object 2 circle at 0,-0.05 size 0.36 fc rgb "#7f8c8d" fillstyle solid 1.0 border lc rgb "#2c3e50" lw 2.2 front
set label 2 "m" at 0,-0.05 center font "Arial Bold,12" tc rgb "#ffffff" front

# Gaya berat, drag, apung
set arrow 5 from 0,-0.41 to 0,-1.32 head filled size 0.14,22 lc rgb "#1f5a99" lw 2.8 front
set arrow 6 from -0.14,0.31 to -0.14,1.18 head filled size 0.14,22 lc rgb "#c0392b" lw 2.8 front
set arrow 7 from 0.14,0.31 to 0.14,0.96 head filled size 0.14,22 lc rgb "#229954" lw 2.8 front

# Sumbu koordinat y=0 di permukaan dan +y ke bawah
set arrow 8 from -1.65,1.35 to -1.65,-1.25 head filled size 0.15,22 lc rgb "#333333" lw 2.2 front
set arrow 9 from -1.80,1.35 to -1.28,1.35 nohead lc rgb "#333333" lw 1.5 dt 2 front
set label 3 "y = 0" at -1.86, 1.35 right font "Arial Bold,11" tc rgb "#333333"
set label 4 "+y, +v(t)" at -1.82, 0.0 right font "Arial Bold,11" tc rgb "#333333"
set label 5 "Fluida ({/Symbol r}_f, {/Symbol h})" at 1.12, 1.14 right font "Arial,11" tc rgb "#1b4f72"
set label 6 "F_g = mg" at 0.12, -0.95 left font "Arial Bold,12" tc rgb "#1f5a99"
set label 7 "F_d(v)" at -0.24, 0.92 right font "Arial Bold,12" tc rgb "#c0392b"
set label 8 "F_b" at 0.24, 0.72 left font "Arial Bold,12" tc rgb "#229954"
set label 9 "Bola Baja r = 1, 3, 5 mm (Gliserin, Oli SAE 30, Air)" at -0.05, -1.84 center font "Arial,11" tc rgb "#444444"
plot NaN notitle

unset object
unset arrow
unset label

set xrange [-2.4:2.4]
set yrange [-2.10:2.20]
set size noratio
set label 1 "(b) Alur Kerja Komputasi dan Verifikasi" at 0, 2.04 center font "Arial Bold,13" tc rgb "#111111"
set object 1 rect from -2.08, 1.06 to 2.08, 1.70 fc rgb "#e8f1fa" fillstyle solid 1.0 border lc rgb "#1f5a99" lw 2.0
set object 2 rect from -2.08, 0.12 to 2.08, 0.76 fc rgb "#e8f1fa" fillstyle solid 1.0 border lc rgb "#1f5a99" lw 2.0
set object 3 rect from -2.08,-0.82 to 2.08,-0.18 fc rgb "#e8f1fa" fillstyle solid 1.0 border lc rgb "#1f5a99" lw 2.0
set object 4 rect from -2.08,-1.76 to 2.08,-1.12 fc rgb "#e8f1fa" fillstyle solid 1.0 border lc rgb "#1f5a99" lw 2.0
set arrow 1 from 0, 1.06 to 0, 0.76 head filled size 0.14,25 lc rgb "#333333" lw 2.2 front
set arrow 2 from 0, 0.12 to 0,-0.18 head filled size 0.14,25 lc rgb "#333333" lw 2.2 front
set arrow 3 from 0,-0.82 to 0,-1.12 head filled size 0.14,25 lc rgb "#333333" lw 2.2 front
set label 2 "1. Model Drag, Added Mass (C_{am}=0.5),\nSumbu +y, Satuan SI dan Domain Re" at 0, 1.38 center font "Arial,11" tc rgb "#111111"
set label 3 "2. Python 3 CLI (Euler dan RK4)\nEksperimen 2 Parameter ({/Symbol h} dan r)" at 0, 0.44 center font "Arial,11" tc rgb "#111111"
set label 4 "3. Validasi Simulink (ode45), Konvergensi\ndan Grafik Ilmiah Gnuplot" at 0,-0.50 center font "Arial,11" tc rgb "#111111"
set label 5 "4. Rantai Instrumentasi Viskometer\ndan Rekomendasi Teknis Terukur" at 0,-1.44 center font "Arial,11" tc rgb "#111111"
plot NaN notitle
unset multiplot

# 7. Diagram Blok Rantai Pengukuran Instrumentasi (Kriteria F)
unset object
unset arrow
unset label
set terminal pngcairo size 1400,360 enhanced font "Arial,12" lw 2
set output "latex/figures/rantai_ukur_fluida_id.png"
set xrange [0:15.2]
set yrange [0:4.0]
unset border
unset tics
unset key

set label 1 "Rantai Pengukuran Instrumentasi Viskometer Bola Jatuh (Dual Photogate + RTD Pt100)" at 7.6, 3.62 center font "Arial Bold,14" tc rgb "#184E77"

set object 1 rect from 0.25, 1.15 to 2.85, 2.90 fc rgb "#e8f1fa" fs solid 1.0 border lc rgb "#184E77" lw 2.0
set object 2 rect from 3.35, 1.15 to 6.15, 2.90 fc rgb "#e8f1fa" fs solid 1.0 border lc rgb "#184E77" lw 2.0
set object 3 rect from 6.65, 1.15 to 9.35, 2.90 fc rgb "#e8f1fa" fs solid 1.0 border lc rgb "#184E77" lw 2.0
set object 4 rect from 9.85, 1.15 to 12.25, 2.90 fc rgb "#e8f1fa" fs solid 1.0 border lc rgb "#184E77" lw 2.0
set object 5 rect from 12.75, 1.15 to 14.95, 2.90 fc rgb "#dff0e5" fs solid 1.0 border lc rgb "#1e7e34" lw 2.0

set arrow 1 from 2.85, 2.02 to 3.35, 2.02 head filled size 0.18,22 lc rgb "#333333" lw 2.2 front
set arrow 2 from 6.15, 2.02 to 6.65, 2.02 head filled size 0.18,22 lc rgb "#333333" lw 2.2 front
set arrow 3 from 9.35, 2.02 to 9.85, 2.02 head filled size 0.18,22 lc rgb "#333333" lw 2.2 front
set arrow 4 from 12.25, 2.02 to 12.75, 2.02 head filled size 0.18,22 lc rgb "#333333" lw 2.2 front

set label 2 "1. Besaran Fisis\nWaktu Tempuh {/Symbol D}t\ndan Suhu T [s, C]" at 1.55, 2.02 center font "Arial,11" tc rgb "#111111"
set label 3 "2. Sensor Ganda\n2x IR Photogate (L)\n+ RTD Pt100 [V, Ohm]" at 4.75, 2.02 center font "Arial,11" tc rgb "#111111"
set label 4 "3. Pengondisi Sinyal\nKomparator TTL +\nBridge 16-bit ADC" at 8.00, 2.02 center font "Arial,11" tc rgb "#111111"
set label 5 "4. Akuisisi MCU\nTimer 10 us +\nKompensasi T" at 11.05, 2.02 center font "Arial,11" tc rgb "#111111"
set label 6 "5. Hitung v_t = L/{/Symbol D}t\nEstimasi {/Symbol h} [Pa{/Symbol \327}s]\n+ Koreksi Wall" at 13.85, 2.02 center font "Arial,11" tc rgb "#111111"

set label 7 "Batas penerapan: jarak masuk y > y_{99%} (oli >= 5 cm), rasio d/D_{tabung} < 0.1 (koreksi Ladenburg), kontrol suhu +/-0.1 C (drift {/Symbol h} 7%/C)" at 7.6, 0.52 center font "Arial,10.5" tc rgb "#444444"
plot NaN notitle
unset output
print "[OK] Semua 7 gambar Topik 2B (Bola Jatuh) selesai dirender."
