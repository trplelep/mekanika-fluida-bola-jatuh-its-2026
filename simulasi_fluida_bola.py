"""
Simulasi Komputasi Gerak Jatuh Bola dalam Fluida Kental — Versi Gabungan Lengkap (Rubrik A-H)
Materi 2: Mekanika Fluida (Topik 2B)
Kelompok: Mukhamad Miftahur Rizqi Kurniawan (2042261003) & Achmad Farel (2042261136)
Departemen Teknik Instrumentasi, Fakultas Vokasi ITS, 2026

Persamaan gerak vertikal (sumbu +y ke bawah dari permukaan fluida) dengan gaya massa tambahan:
    (m + C_am * rho_f * V) * dv/dt = (rho_b - rho_f) * V * g - F_d(v)
    dy/dt                          = v
    dengan C_am = 0 (massa murni) dan C_am = 0.5 (gaya massa tambahan / added mass untuk bola).

Fitur Utama Gabungan (Kriteria C, D, E):
  - Konfigurasi parameter terpusat + argumen CLI (argparse) termasuk --cam.
  - Eksperimen Numerik Terkontrol >= 2 parameter x >= 3 nilai + efek transien added mass:
      * Parameter 1: Jenis/viskositas fluida eta (Gliserin, Oli SAE 30, Air pada r = 3.0 mm)
      * Parameter 2: Jari-jari bola r (1.0 mm, 3.0 mm, 5.0 mm pada Oli SAE 30)
      * Analisis Transien Added Mass: C_am = 0.0 vs C_am = 0.5 pada Oli SAE 30 & Air
  - Perbandingan 3 model drag (Hukum Stokes, Drag Kuadratik Newton, Korelasi White).
  - Verifikasi otomatis: solusi analitik batas, konvergensi Euler vs RK4, dan 4 uji konsistensi
    fisis (keseimbangan gaya tunak, limit Re->0, monotonisitas v, invariansi v_t terhadap added mass).
  - Siap divalidasi silang dengan keluaran MATLAB/Simulink (ode45) via buat_simulink_fluida.m.
"""

import argparse
import json
import math
import os


# ==============================================================================
# 1. KONFIGURASI PARAMETER DEFAULT (SUMBER TERLACAK DI LAPORAN TABEL 1.1)
# ==============================================================================
DEFAULT_CONFIG = {
    "g": 9.81,           # m/s^2
    "radius_mm": 3.0,    # mm (bola baja acuan, D = 6.0 mm)
    "rho_bola": 7850.0,  # kg/m^3 (baja karbon standar)
    "cd_newton": 0.47,   # koefisien drag bola rezim Newton subkritis
    "cam": 0.5,          # koefisien added mass bola (0.5 untuk bola sferis)
    "dt": 0.0005,        # s (0.5 ms)
    "t_max": 0.50,       # s
}

FLUIDA = {
    "gliserin": {"nama": "Gliserin",   "rho": 1260.0, "eta": 1.412},
    "oli":      {"nama": "Oli SAE 30", "rho": 890.0,  "eta": 0.290},
    "air":      {"nama": "Air",        "rho": 998.0,  "eta": 1.002e-3},
}

RADIUS_SWEEP_MM = [1.0, 3.0, 5.0]  # Parameter ke-2 (3 nilai terkontrol pada Oli SAE 30)


# ==============================================================================
# 2. MODEL FISIKA & SOLVER NUMERIK TERSTRUKTUR
# ==============================================================================
def sphere_props(r: float, rho_b: float):
    vol = (4.0 / 3.0) * math.pi * r**3
    area = math.pi * r**2
    mass = rho_b * vol
    return vol, area, mass


def reynolds_number(v: float, r: float, rho_f: float, eta: float) -> float:
    return (2.0 * rho_f * r * abs(v)) / eta


def drag_force(v: float, r: float, rho_f: float, eta: float, model: str, cd_newton: float = 0.47) -> float:
    if v <= 0.0:
        return 0.0
    area = math.pi * r * r
    if model == "stokes":
        return 6.0 * math.pi * eta * r * v
    elif model == "kuadratik":
        return 0.5 * rho_f * cd_newton * area * v * v
    elif model == "white":
        Re = reynolds_number(v, r, rho_f, eta)
        if Re < 1e-8:
            return 6.0 * math.pi * eta * r * v
        Cd = (24.0 / Re) + (6.0 / (1.0 + math.sqrt(Re))) + 0.4
        return 0.5 * rho_f * Cd * area * v * v
    raise ValueError(f"Model tidak dikenal: {model}")


def dv_dt(v: float, r: float, rho_b: float, rho_f: float, eta: float, model: str,
          g: float = 9.81, cd_newton: float = 0.47, cam: float = 0.0) -> float:
    vol, _, mass = sphere_props(r, rho_b)
    m_eff = mass + cam * rho_f * vol
    F_net_grav = (rho_b - rho_f) * vol * g
    return (F_net_grav - drag_force(v, r, rho_f, eta, model, cd_newton)) / m_eff


def vt_stokes(r: float, rho_b: float, rho_f: float, eta: float, g: float = 9.81) -> float:
    return (2.0 * r * r * (rho_b - rho_f) * g) / (9.0 * eta)


def v_analitik_stokes(t: float, r: float, rho_b: float, rho_f: float, eta: float,
                      g: float = 9.81, cam: float = 0.0) -> float:
    vol, _, mass = sphere_props(r, rho_b)
    m_eff = mass + cam * rho_f * vol
    vt = vt_stokes(r, rho_b, rho_f, eta, g)
    tau = m_eff / (6.0 * math.pi * eta * r)
    return vt * (1.0 - math.exp(-t / tau))


def vt_kuadratik(r: float, rho_b: float, rho_f: float, g: float = 9.81, cd_newton: float = 0.47) -> float:
    return math.sqrt((8.0 * r * (rho_b - rho_f) * g) / (3.0 * rho_f * cd_newton))


def v_analitik_kuadratik(t: float, r: float, rho_b: float, rho_f: float,
                         g: float = 9.81, cd_newton: float = 0.47) -> float:
    g_eff = (1.0 - rho_f / rho_b) * g
    vtq = vt_kuadratik(r, rho_b, rho_f, g, cd_newton)
    return vtq * math.tanh((g_eff / vtq) * t)


def simulate_sphere(r: float, rho_b: float, rho_f: float, eta: float, model: str = "white",
                    t_max: float = 0.50, dt: float = 0.0005, method: str = "rk4",
                    g: float = 9.81, cd_newton: float = 0.47, cam: float = 0.0):
    n_steps = int(round(t_max / dt))
    t, v, y = 0.0, 0.0, 0.0
    history = [(t, v, y, 0.0)]

    for i in range(1, n_steps + 1):
        if method == "euler":
            a = dv_dt(v, r, rho_b, rho_f, eta, model, g, cd_newton, cam)
            y += dt * v
            v += dt * a
        else:
            k1_v, k1_y = dv_dt(v, r, rho_b, rho_f, eta, model, g, cd_newton, cam), v
            v2 = max(0.0, v + 0.5 * dt * k1_v)
            k2_v, k2_y = dv_dt(v2, r, rho_b, rho_f, eta, model, g, cd_newton, cam), v2
            v3 = max(0.0, v + 0.5 * dt * k2_v)
            k3_v, k3_y = dv_dt(v3, r, rho_b, rho_f, eta, model, g, cd_newton, cam), v3
            v4 = max(0.0, v + dt * k3_v)
            k4_v, k4_y = dv_dt(v4, r, rho_b, rho_f, eta, model, g, cd_newton, cam), v4
            v += (dt / 6.0) * (k1_v + 2.0 * k2_v + 2.0 * k3_v + k4_v)
            y += (dt / 6.0) * (k1_y + 2.0 * k2_y + 2.0 * k3_y + k4_y)

        t = i * dt
        Re = reynolds_number(v, r, rho_f, eta)
        history.append((t, v, y, Re))
    return history


def waktu_99_persen(history):
    vt = history[-1][1]
    target = 0.99 * vt
    for t, v, _, _ in history:
        if v >= target:
            return t
    return history[-1][0]


def nilai_pada_t(history, t_target: float) -> float:
    best = min(history, key=lambda row: abs(row[0] - t_target))
    return best[1]


# ==============================================================================
# 3. UJI KONSISTENSI FISIS (KRITERIA D)
# ==============================================================================
def run_consistency_checks(hists_map, hist_oli_am, r, rho_b, g, cd_newton):
    vol, _, _ = sphere_props(r, rho_b)
    force_res = {}
    monotone_all = True
    for key, hist in hists_map.items():
        rho_f, eta = FLUIDA[key]["rho"], FLUIDA[key]["eta"]
        vt = hist[-1][1]
        F_eff = (rho_b - rho_f) * vol * g
        F_d = drag_force(vt, r, rho_f, eta, "white", cd_newton)
        force_res[key] = round(abs(F_eff - F_d) / F_eff * 100.0, 5)
        for j in range(1, len(hist)):
            if hist[j][1] < hist[j - 1][1] - 1e-12:
                monotone_all = False
                break

    # Uji limit Re -> 0 (Re = 1e-4) pada gliserin: F_white / F_stokes -> 1
    v_tiny = 1e-4 * FLUIDA["gliserin"]["eta"] / (2.0 * FLUIDA["gliserin"]["rho"] * r)
    fd_w = drag_force(v_tiny, r, FLUIDA["gliserin"]["rho"], FLUIDA["gliserin"]["eta"], "white", cd_newton)
    fd_s = drag_force(v_tiny, r, FLUIDA["gliserin"]["rho"], FLUIDA["gliserin"]["eta"], "stokes", cd_newton)
    ratio_limit = fd_w / fd_s

    # Uji invariansi kecepatan terminal terhadap added mass (Cam=0.5 vs Cam=0) di Oli SAE 30
    vt_oli_pure = hists_map["oli"][-1][1]
    vt_oli_am = hist_oli_am[-1][1]
    dev_vt_am_pct = abs(vt_oli_am - vt_oli_pure) / vt_oli_pure * 100.0

    return {
        "residu_keseimbangan_gaya_akhir_pct": force_res,
        "rasio_limit_white_vs_stokes_Re1e-4": round(ratio_limit, 6),
        "deviasi_vt_added_mass_oli_pct": round(dev_vt_am_pct, 6),
        "kecepatan_monoton_naik": monotone_all,
        "semua_uji_lulus": (
            force_res["gliserin"] < 0.01
            and force_res["oli"] < 0.01
            and abs(ratio_limit - 1.0) < 0.001
            and dev_vt_am_pct < 0.01
            and monotone_all
        ),
    }


# ==============================================================================
# 4. PROGRAM UTAMA & ARGUMEN CLI
# ==============================================================================
def parse_args():
    p = argparse.ArgumentParser(description="Simulasi Gerak Jatuh Bola dalam Fluida Kental — Topik 2B")
    p.add_argument("--radius-mm", type=float, default=DEFAULT_CONFIG["radius_mm"], help="Jari-jari bola baja acuan (mm)")
    p.add_argument("--rho-bola", type=float, default=DEFAULT_CONFIG["rho_bola"], help="Massa jenis bola (kg/m^3)")
    p.add_argument("--cam", type=float, default=DEFAULT_CONFIG["cam"], help="Koefisien gaya massa tambahan (default: 0.5)")
    p.add_argument("--dt", type=float, default=DEFAULT_CONFIG["dt"], help="Langkah waktu RK4 (s)")
    p.add_argument("--tmax", type=float, default=DEFAULT_CONFIG["t_max"], help="Durasi simulasi (s)")
    p.add_argument("--out-dir", type=str, default=None, help="Folder keluaran data (default: ./data)")
    return p.parse_args()


def main():
    args = parse_args()
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = args.out_dir if args.out_dir else os.path.join(script_dir, "data")
    os.makedirs(data_dir, exist_ok=True)

    g = DEFAULT_CONFIG["g"]
    cd_n = DEFAULT_CONFIG["cd_newton"]
    cam_val = args.cam
    r_ref = args.radius_mm * 1e-3
    rho_b = args.rho_bola
    dt_fine, t_max = args.dt, args.tmax
    stride = max(1, int(round(0.002 / dt_fine)))

    # --- Eksperimen 1 (Parameter 1): Variasi Fluida/Viskositas (3 nilai terkontrol) ---
    hist_glis = simulate_sphere(r_ref, rho_b, FLUIDA["gliserin"]["rho"], FLUIDA["gliserin"]["eta"], "white", t_max, dt_fine, "rk4", g, cd_n, 0.0)
    hist_oli  = simulate_sphere(r_ref, rho_b, FLUIDA["oli"]["rho"],      FLUIDA["oli"]["eta"],      "white", t_max, dt_fine, "rk4", g, cd_n, 0.0)
    hist_air  = simulate_sphere(r_ref, rho_b, FLUIDA["air"]["rho"],      FLUIDA["air"]["eta"],      "white", t_max, dt_fine, "rk4", g, cd_n, 0.0)

    # Simulasi Added Mass (Cam = 0.5) pada Oli SAE 30 dan Air
    rho_oli, eta_oli = FLUIDA["oli"]["rho"], FLUIDA["oli"]["eta"]
    hist_oli_am = simulate_sphere(r_ref, rho_b, rho_oli, eta_oli, "white", t_max, dt_fine, "rk4", g, cd_n, cam_val)
    hist_air_am = simulate_sphere(r_ref, rho_b, FLUIDA["air"]["rho"], FLUIDA["air"]["eta"], "white", t_max, dt_fine, "rk4", g, cd_n, cam_val)

    with open(os.path.join(data_dir, "fluida_perbandingan_fluida.dat"), "w", encoding="utf-8") as f:
        f.write(f"# Eksperimen Parameter 1: v(t) pada 3 Fluida (r = {args.radius_mm:.1f} mm, Model White RK4)\n")
        f.write("# t(s)  v_gliserin(m/s)  v_oli(m/s)  v_air(m/s)\n")
        for idx in range(0, len(hist_air), stride):
            t = hist_air[idx][0]
            f.write(f"{t:8.4f} {hist_glis[idx][1]:12.6f} {hist_oli[idx][1]:12.6f} {hist_air[idx][1]:12.6f}\n")

    # --- Eksperimen 2 (Parameter 2): Variasi Jari-jari Bola r (3 nilai pada Oli SAE 30) ---
    r_hists = []
    r_results = []
    for r_mm in RADIUS_SWEEP_MM:
        r_m = r_mm * 1e-3
        hr = simulate_sphere(r_m, rho_b, rho_oli, eta_oli, "white", t_max, dt_fine, "rk4", g, cd_n, 0.0)
        r_hists.append(hr)
        vt_w = hr[-1][1]
        Re_w = hr[-1][3]
        vt_s = vt_stokes(r_m, rho_b, rho_oli, eta_oli, g)
        vt_q = vt_kuadratik(r_m, rho_b, rho_oli, g, cd_n)
        _, _, m_b = sphere_props(r_m, rho_b)
        r_results.append({
            "radius_mm": r_mm,
            "massa_g": round(m_b * 1000.0, 4),
            "vt_stokes_ms": round(vt_s, 4),
            "vt_kuadratik_ms": round(vt_q, 4),
            "vt_white_rk4_ms": round(vt_w, 4),
            "Re_terminal": round(Re_w, 3),
            "t99_s": round(waktu_99_persen(hr), 4),
            "dev_stokes_pct": round(abs(vt_s - vt_w) / vt_w * 100.0, 2),
        })

    with open(os.path.join(data_dir, "fluida_variasi_radius.dat"), "w", encoding="utf-8") as f:
        f.write("# Eksperimen Parameter 2: Variasi Jari-jari Bola Baja pada Oli SAE 30 (Model White RK4)\n")
        f.write("# t(s)  v_r1mm(m/s)  v_r3mm(m/s)  v_r5mm(m/s)  Re_r1mm  Re_r3mm  Re_r5mm\n")
        for idx in range(0, len(r_hists[0]), stride):
            t = r_hists[0][idx][0]
            if t > 0.35:
                break
            f.write(
                f"{t:8.4f} {r_hists[0][idx][1]:12.6f} {r_hists[1][idx][1]:12.6f} {r_hists[2][idx][1]:12.6f} "
                f"{r_hists[0][idx][3]:10.4f} {r_hists[1][idx][3]:10.4f} {r_hists[2][idx][3]:10.4f}\n"
            )

    # --- Eksperimen 3: Perbandingan 3 Model Drag + Added Mass (Cam=0.5) pada Oli SAE 30 ---
    t_oli_max = 0.30
    hist_oli_w = simulate_sphere(r_ref, rho_b, rho_oli, eta_oli, "white", t_oli_max, dt_fine, "rk4", g, cd_n, 0.0)
    hist_oli_s = simulate_sphere(r_ref, rho_b, rho_oli, eta_oli, "stokes", t_oli_max, dt_fine, "rk4", g, cd_n, 0.0)
    hist_oli_w_am = simulate_sphere(r_ref, rho_b, rho_oli, eta_oli, "white", t_oli_max, dt_fine, "rk4", g, cd_n, cam_val)
    with open(os.path.join(data_dir, "fluida_perbandingan_model_oli.dat"), "w", encoding="utf-8") as f:
        f.write(f"# Perbandingan 3 Model Gaya Hambat + Added Mass (Cam={cam_val}) pada Oli SAE 30 (r = 3 mm)\n")
        f.write("# t(s)  v_stokes_an  v_kuadratik_an  v_white_rk4  v_stokes_rk4  v_white_added_mass\n")
        for idx in range(0, len(hist_oli_w), stride):
            t = hist_oli_w[idx][0]
            f.write(f"{t:8.4f} {v_analitik_stokes(t, r_ref, rho_b, rho_oli, eta_oli, g):12.6f} "
                    f"{v_analitik_kuadratik(t, r_ref, rho_b, rho_oli, g, cd_n):12.6f} "
                    f"{hist_oli_w[idx][1]:12.6f} {hist_oli_s[idx][1]:12.6f} {hist_oli_w_am[idx][1]:12.6f}\n")

    # --- Dataset 4: Evolusi Re(t) & y(t) ---
    with open(os.path.join(data_dir, "fluida_posisi_reynolds.dat"), "w", encoding="utf-8") as f:
        f.write("# Evolusi Bilangan Reynolds Re(t) dan Kedalaman Jatuh y(t)\n")
        f.write("# t(s)  Re_gliserin  Re_oli  Re_air  y_gliserin(m)  y_oli(m)  y_air(m)\n")
        for idx in range(1, len(hist_air), stride):
            t = hist_air[idx][0]
            f.write(f"{t:8.4f} {hist_glis[idx][3]:12.6f} {hist_oli[idx][3]:12.6f} {hist_air[idx][3]:12.4f} "
                    f"{hist_glis[idx][2]:12.6f} {hist_oli[idx][2]:12.6f} {hist_air[idx][2]:12.6f}\n")

    # --- Dataset 5: Konvergensi Galat Euler vs RK4 (Analitik Stokes di Oli) ---
    t_val = 0.25
    dt_list = [0.02, 0.01, 0.005, 0.0025, 0.001, 0.0005, 0.0002]
    error_rows = []
    with open(os.path.join(data_dir, "fluida_error_konvergensi.dat"), "w", encoding="utf-8") as f:
        f.write("# Konvergensi Galat Relatif Maksimum (%) Euler vs RK4 (Analitik Stokes Oli SAE 30)\n")
        f.write("# dt(s)  err_rel_euler(%)  err_rel_rk4(%)  err_abs_euler(m/s)  err_abs_rk4(m/s)\n")
        for dt_t in dt_list:
            he = simulate_sphere(r_ref, rho_b, rho_oli, eta_oli, "stokes", t_val, dt_t, "euler", g, cd_n, 0.0)
            hr = simulate_sphere(r_ref, rho_b, rho_oli, eta_oli, "stokes", t_val, dt_t, "rk4", g, cd_n, 0.0)
            mre, mae = 0.0, 0.0
            for t, v, _, _ in he[1:]:
                ve = v_analitik_stokes(t, r_ref, rho_b, rho_oli, eta_oli, g)
                ae = abs(v - ve)
                mae = max(mae, ae)
                mre = max(mre, (ae / ve) * 100.0 if ve > 0 else 0.0)
            mrr, mar = 0.0, 0.0
            for t, v, _, _ in hr[1:]:
                ve = v_analitik_stokes(t, r_ref, rho_b, rho_oli, eta_oli, g)
                ae = abs(v - ve)
                mar = max(mar, ae)
                mrr = max(mrr, (ae / ve) * 100.0 if ve > 0 else 0.0)
            error_rows.append({"dt": dt_t, "rel_euler_pct": mre, "rel_rk4_pct": mrr, "abs_euler": mae, "abs_rk4": mar})
            f.write(f"{dt_t:8.5f} {mre:16.8e} {mrr:16.8e} {mae:16.8e} {mar:16.8e}\n")

    # Ringkasan Eksperimen 1
    ringkasan_fluida = {}
    hists_map = {"gliserin": hist_glis, "oli": hist_oli, "air": hist_air}
    for key, hist in hists_map.items():
        rf, et = FLUIDA[key]["rho"], FLUIDA[key]["eta"]
        vt_w, Re_w = hist[-1][1], hist[-1][3]
        vt_s = vt_stokes(r_ref, rho_b, rf, et, g)
        vt_q = vt_kuadratik(r_ref, rho_b, rf, g, cd_n)
        t99 = waktu_99_persen(hist)
        y99 = next((y for t, _, y, _ in hist if t >= t99), hist[-1][2])
        ringkasan_fluida[key] = {
            "nama": FLUIDA[key]["nama"], "rho_kgm3": rf, "eta_Pas": et,
            "vt_stokes_ms": round(vt_s, 4), "vt_kuadratik_ms": round(vt_q, 4),
            "vt_white_rk4_ms": round(vt_w, 4), "Re_terminal": round(Re_w, 3),
            "t99_s": round(t99, 4), "y99_cm": round(y99 * 100.0, 2),
            "dev_stokes_pct": round(abs(vt_s - vt_w) / vt_w * 100.0, 2),
            "dev_kuadratik_pct": round(abs(vt_q - vt_w) / vt_w * 100.0, 2),
        }

    # Ringkasan Efek Added Mass
    v_oli_001_pure = nilai_pada_t(hist_oli, 0.01)
    v_oli_001_am   = nilai_pada_t(hist_oli_am, 0.01)
    v_air_005_pure = nilai_pada_t(hist_air, 0.05)
    v_air_005_am   = nilai_pada_t(hist_air_am, 0.05)
    t99_oli_am = waktu_99_persen(hist_oli_am)
    t99_air_am = waktu_99_persen(hist_air_am)
    added_mass_summary = {
        "cam": cam_val,
        "oli_t001_pure_ms": round(v_oli_001_pure, 6),
        "oli_t001_am_ms": round(v_oli_001_am, 6),
        "oli_penurunan_t001_pct": round((v_oli_001_pure - v_oli_001_am) / v_oli_001_pure * 100.0, 2),
        "oli_t99_pure_s": ringkasan_fluida["oli"]["t99_s"],
        "oli_t99_am_s": round(t99_oli_am, 4),
        "oli_vt_pure_ms": round(hist_oli[-1][1], 6),
        "oli_vt_am_ms": round(hist_oli_am[-1][1], 6),
        "air_t005_pure_ms": round(v_air_005_pure, 6),
        "air_t005_am_ms": round(v_air_005_am, 6),
        "air_penurunan_t005_pct": round((v_air_005_pure - v_air_005_am) / v_air_005_pure * 100.0, 2),
        "air_t99_pure_s": ringkasan_fluida["air"]["t99_s"],
        "air_t99_am_s": round(t99_air_am, 4),
    }

    checks = run_consistency_checks(hists_map, hist_oli_am, r_ref, rho_b, g, cd_n)
    vol_ref, _, mass_ref = sphere_props(r_ref, rho_b)
    summary = {
        "bola": {"radius_mm": args.radius_mm, "rho_kgm3": rho_b, "massa_g": round(mass_ref * 1000.0, 4), "volume_cm3": round(vol_ref * 1e6, 5)},
        "eksperimen_1_fluida": ringkasan_fluida,
        "eksperimen_2_variasi_radius_oli": r_results,
        "analisis_added_mass": added_mass_summary,
        "uji_konsistensi": checks,
        "konvergensi_error_oli": error_rows,
    }
    with open(os.path.join(data_dir, "ringkasan_fluida.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("=== SIMULASI TOPIK 2B (BOLA JATUH — VERSI GABUNGAN LENGKAP) SELESAI ===")
    print(f"Eksperimen 1 — Variasi Jenis Fluida (r = {args.radius_mm:.1f} mm, rho_b = {args.rho_bola:.0f} kg/m^3):")
    for inf in ringkasan_fluida.values():
        print(f"  {inf['nama']:11s} | vt_W={inf['vt_white_rk4_ms']:.4f} m/s | Re={inf['Re_terminal']:7.3f} | t99={inf['t99_s']:.4f} s (y99={inf['y99_cm']:5.2f} cm) | DevS={inf['dev_stokes_pct']:8.2f}%")
    print("Eksperimen 2 — Variasi Jari-jari Bola pada Oli SAE 30:")
    for row in r_results:
        print(f"  r={row['radius_mm']:.1f} mm | m={row['massa_g']:6.4f} g | vt_S={row['vt_stokes_ms']:.4f} | vt_W={row['vt_white_rk4_ms']:.4f} m/s | Re={row['Re_terminal']:6.3f} | t99={row['t99_s']:.4f} s | DevS={row['dev_stokes_pct']:6.2f}%")
    print(f"Efek Added Mass (Cam={cam_val}): Oli t=0.01 s: {v_oli_001_pure:.6f} -> {v_oli_001_am:.6f} m/s (-{added_mass_summary['oli_penurunan_t001_pct']:.2f}%), t99: {added_mass_summary['oli_t99_pure_s']:.4f} -> {t99_oli_am:.4f} s | "
          f"Air t=0.05 s: {v_air_005_pure:.6f} -> {v_air_005_am:.6f} m/s (-{added_mass_summary['air_penurunan_t005_pct']:.2f}%)")
    print(f"Uji Konsistensi: Residu gaya = {checks['residu_keseimbangan_gaya_akhir_pct']} | Limit Re=1e-4 = {checks['rasio_limit_white_vs_stokes_Re1e-4']} | Dev vt AM = {checks['deviasi_vt_added_mass_oli_pct']}% | Lulus = {checks['semua_uji_lulus']}")


if __name__ == "__main__":
    main()
