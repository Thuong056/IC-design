import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = r"c:\Documents\Antigravity\Two_Stage_OpAmp"
DATA = os.path.join(BASE, "data")
FIGS = os.path.join(BASE, "figures")

def load_ocn(fname, ncols):
    rows = []
    with open(os.path.join(DATA, fname), "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) >= ncols:
                try:
                    rows.append([float(p) for p in parts[:ncols]])
                except ValueError:
                    continue
    return np.array(rows)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.0,
    "axes.titlesize": 10.0,
    "axes.labelsize": 9.0,
    "legend.fontsize": 8.0,
})

# ==============================================================================
# PLOT 1: ICMR (Unity-Gain DC Sweep) & Open-Loop Output Swing
# ==============================================================================
icmr = load_ocn("icmr_nn.txt", 8)  # vcm, vi, vo, err, slope, vtail, n1, n2
vcm = icmr[:, 0]
vo_ic = icmr[:, 2]
err_mv = icmr[:, 3] * 1e3
slope = icmr[:, 4]

sw = load_ocn("swing_nn.txt", 3)   # vid, vo, av
vid_mv = sw[:, 0] * 1e3
vo_sw = sw[:, 1]
av_db = 20.0 * np.log10(np.maximum(np.abs(sw[:, 2]), 1e-3))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.35), dpi=240)
fig.patch.set_facecolor("white")

# Left: ICMR
ax1.axvspan(0.16, 0.75, color="#E8F5E9", alpha=0.85, label="Vùng 8/8 MOS bão hòa (0.16–0.75 V)")
ax1.axvspan(0.75, 1.185, color="#FFF8E1", alpha=0.75, label="Tracking slope≥0.99 (M5 triode)")
ax1.plot(vcm, vcm, color="#78909C", linestyle="--", linewidth=1.2, label="Lý tưởng (VOUT = VIN)")
ax1.plot(vcm, vo_ic, color="#1565C0", linewidth=2.0, label="VOUT đo Spectre (NN)")
ax1.axvline(0.16, color="#2E7D32", linestyle=":", linewidth=1.1)
ax1.axvline(0.75, color="#2E7D32", linestyle=":", linewidth=1.1)
ax1.set_title("ICMR — Quét DC Unity-Gain (NN, 27°C)")
ax1.set_xlabel("Điện áp đồng pha ngõ vào $V_{CM}$ (V)")
ax1.set_ylabel("Điện áp ngõ ra $V_{OUT}$ (V)")
ax1.set_xlim(0.0, 1.2)
ax1.set_ylim(0.0, 1.25)
ax1.grid(True, linestyle=":", alpha=0.55)
ax1.legend(loc="upper left", fontsize=7.2, framealpha=0.95)
ax1.text(0.41, 0.08, "VOS(@0.6V) = -9.2 µV\nICMR (all sat): 0.16–0.75 V\nTracking (≥0.99): 0.185–1.185 V",
         fontsize=7.1, bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#1565C0", alpha=0.95))

# Right: Output Swing (VOUT & Av vs Vid)
ax2_r = ax2.twinx()
l1, = ax2.plot(vid_mv, vo_sw, color="#1565C0", linewidth=2.0, label="$V_{OUT}$ (V)")
l2, = ax2_r.plot(vid_mv, av_db, color="#C62828", linestyle="--", linewidth=1.6, label="$A_v = dV_{OUT}/dV_{id}$ (dB)")
ax2.axhline(0.2133, color="#2E7D32", linestyle=":", linewidth=1.0)
ax2.axhline(1.0079, color="#2E7D32", linestyle=":", linewidth=1.0)
ax2.axhspan(0.2133, 1.0079, color="#E3F2FD", alpha=0.45)
ax2.set_title("Biên độ ngõ ra (Output Swing) — Vòng hở")
ax2.set_xlabel("Điện áp vi sai $V_{id} = V_{INP} - V_{INN}$ (mV)")
ax2.set_ylabel("$V_{OUT}$ (V)", color="#1565C0")
ax2_r.set_ylabel("Độ lợi vi sai lớn $A_v$ (dB)", color="#C62828")
ax2.set_xlim(-2.0, 2.0)
ax2.set_ylim(0.0, 1.25)
ax2_r.set_ylim(20, 66)
ax2.grid(True, linestyle=":", alpha=0.55)
ax2.legend(handles=[l1, l2], loc="lower right", fontsize=7.6, framealpha=0.95)
ax2.text(-1.90, 0.88, "Swing (-6 dB):\n0.213 V – 1.008 V\n(0.795 Vpp, 66.2% VDD)",
         fontsize=7.3, bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#2E7D32", alpha=0.95))

plt.tight_layout()
plt.savefig(os.path.join(FIGS, "plot_icmr_swing.png"), dpi=240)
plt.close(fig)

# ==============================================================================
# PLOT 2: CMRR(f) and PSRR+(f) / PSRR-(f)
# ==============================================================================
adm  = load_ocn("adm_nn.txt", 2)
acm  = load_ocn("acm_nn.txt", 2)
avdd = load_ocn("avdd_nn.txt", 2)
avss = load_ocn("avss_nn.txt", 2)

f_c = adm[:, 0]
cmrr_db = adm[:, 1] - acm[:, 1]
psrrp_db = adm[:, 1] - avdd[:, 1]
psrrm_db = adm[:, 1] - avss[:, 1]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.35), dpi=240)
fig.patch.set_facecolor("white")

# Left: CMRR
ax1.semilogx(f_c, cmrr_db, color="#1565C0", linewidth=2.1, label="CMRR = $|A_{dm}/A_{cm}|$")
ax1.semilogx(f_c, adm[:, 1], color="#2E7D32", linestyle="--", linewidth=1.4, label="$|A_{dm}|$ (59.62 dB)")
ax1.semilogx(f_c, acm[:, 1], color="#78909C", linestyle=":", linewidth=1.5, label="$|A_{cm}|$ (-6.56 dB)")
ax1.scatter([1, 1e6, 10e6], [cmrr_db[0], np.interp(1e6, f_c, cmrr_db), np.interp(10e6, f_c, cmrr_db)],
            color="#1565C0", s=24, zorder=5)
ax1.annotate("DC–1 MHz:\n66.18 dB", xy=(1e4, 66.18), xytext=(1e2, 42),
             arrowprops=dict(arrowstyle="->", color="#1565C0", lw=1.0),
             fontsize=8.0, fontweight="bold", color="#1565C0",
             bbox=dict(boxstyle="round,pad=0.22", fc="#E3F2FD", ec="#1565C0"))
ax1.set_title("Hệ số nén đồng pha CMRR (NN, 27°C)")
ax1.set_xlabel("Tần số (Hz)")
ax1.set_ylabel("Biên độ (dB)")
ax1.set_xlim(1, 1e9)
ax1.set_ylim(-30, 82)
ax1.grid(True, which="both", linestyle=":", alpha=0.5)
ax1.legend(loc="lower left", fontsize=7.6, framealpha=0.95)

# Right: PSRR+ & PSRR-
ax2.semilogx(f_c, psrrp_db, color="#1565C0", linewidth=2.1, label="PSRR+ (VDD): 83.34 dB @ DC")
ax2.semilogx(f_c, psrrm_db, color="#C62828", linestyle="--", linewidth=2.0, label="PSRR− (VSS): 64.12 dB @ DC")
ax2.axvline(49.7e3, color="#C62828", linestyle=":", linewidth=1.0, alpha=0.7)
ax2.annotate("Cực chính $f_{p1} \\approx 50$ kHz\n(Cc ghép nhiễu VSS→VOUT)",
             xy=(50e3, 58), xytext=(1.5e2, 22),
             arrowprops=dict(arrowstyle="->", color="#C62828", lw=1.0),
             fontsize=7.6, color="#C62828",
             bbox=dict(boxstyle="round,pad=0.22", fc="#FFEBEE", ec="#C62828"))
ax2.set_title("Hệ số nén nhiễu nguồn PSRR+ / PSRR− (NN)")
ax2.set_xlabel("Tần số (Hz)")
ax2.set_ylabel("PSRR (dB)")
ax2.set_xlim(1, 1e9)
ax2.set_ylim(-5, 95)
ax2.grid(True, which="both", linestyle=":", alpha=0.5)
ax2.legend(loc="lower left", fontsize=7.6, framealpha=0.95)

plt.tight_layout()
plt.savefig(os.path.join(FIGS, "plot_cmrr_psrr.png"), dpi=240)
plt.close(fig)

# ==============================================================================
# PLOT 3: Input-Referred Noise & Load Capacitance (CL) Sweep
# ==============================================================================
ns = load_ocn("noise_nn.txt", 3)   # freq, in_V/rtHz, out_V/rtHz
f_n = ns[:, 0]
in_nv = ns[:, 1] * 1e9

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.35), dpi=240)
fig.patch.set_facecolor("white")

# Left: Noise Spectral Density
ax1.loglog(f_n, in_nv, color="#1565C0", linewidth=2.1, label="Mật độ nhiễu ngõ vào $v_{n,in}$")
# Thermal floor reference (~15.56 nV/rtHz)
floor_val = 15.56
ax1.axhline(floor_val, color="#2E7D32", linestyle="--", linewidth=1.2, label=f"Nền nhiễu nhiệt ≈ {floor_val:.1f} nV/$\\sqrt{{\\mathrm{{Hz}}}}$")
# Find 1/f corner where in_nv = sqrt(2)*floor_val (~22 nV/rtHz)
fc_idx = np.argmin(np.abs(in_nv - np.sqrt(2) * floor_val))
fc_hz = f_n[fc_idx]
ax1.scatter([fc_hz], [in_nv[fc_idx]], color="#C62828", s=30, zorder=5)
ax1.annotate(f"Tần số góc 1/f\n$f_c \\approx {fc_hz/1e3:.0f}$ kHz",
             xy=(fc_hz, in_nv[fc_idx]), xytext=(fc_hz * 3.0, 120),
             arrowprops=dict(arrowstyle="->", color="#C62828", lw=1.0),
             fontsize=7.8, fontweight="bold", color="#C62828",
             bbox=dict(boxstyle="round,pad=0.22", fc="#FFEBEE", ec="#C62828"))
ax1.text(2.5, 18.0, "Tổng nhiễu tích phân\n[10 Hz–10 MHz]:\n51.92 µVrms\n(M3/M4 1/f: 74.4%)\n(M1/M2 1/f: 17.9%)",
         fontsize=7.3, bbox=dict(boxstyle="round,pad=0.25", fc="#E3F2FD", ec="#1565C0", alpha=0.95))
ax1.set_title("Mật độ phổ nhiễu quy đổi ngõ vào (NN, 27°C)")
ax1.set_xlabel("Tần số (Hz)")
ax1.set_ylabel("Nhiễu ngõ vào (nV/$\\sqrt{\\mathrm{Hz}}$)")
ax1.set_xlim(1, 1e8)
ax1.set_ylim(10, 8000)
ax1.grid(True, which="both", linestyle=":", alpha=0.5)
ax1.legend(loc="upper right", fontsize=7.4, framealpha=0.95)

# Right: CL Sweep (Phase Margin & UGBW vs CL)
cl_vals = [0.5, 1.0, 2.0, 5.0, 10.0]
ugbw_cl = [47.73, 46.34, 42.71, 33.83, 26.09]
pm_cl   = [83.53, 76.54, 65.56, 48.21, 36.85]

ax2_r = ax2.twinx()
b1, = ax2.plot(cl_vals, pm_cl, color="#1565C0", marker="o", linewidth=2.0, markersize=6, label="Biên pha PM (°)")
b2, = ax2_r.plot(cl_vals, ugbw_cl, color="#E65100", marker="s", linestyle="--", linewidth=1.8, markersize=5.5, label="Băng thông UGBW (MHz)")
ax2.axhline(60.0, color="#2E7D32", linestyle=":", linewidth=1.2)
ax2.text(4.5, 61.8, "Ngưỡng ổn định PM = 60°", fontsize=7.3, color="#2E7D32", fontweight="bold")
ax2.scatter([2.0], [65.56], color="#1565C0", s=75, facecolors="none", edgecolors="#C62828", linewidths=1.8, zorder=6)
ax2.annotate("Điểm thiết kế\n$C_L = 2$ pF\nPM = 65.56°", xy=(2.0, 65.56), xytext=(2.8, 74),
             arrowprops=dict(arrowstyle="->", color="#C62828", lw=1.0),
             fontsize=7.6, fontweight="bold", color="#C62828",
             bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#C62828"))
ax2.set_title("Độ nhạy ổn định theo tụ tải $C_L$ (NN, 27°C)")
ax2.set_xlabel("Tụ tải $C_L$ (pF)")
ax2.set_ylabel("Phase Margin (°)", color="#1565C0")
ax2_r.set_ylabel("UGBW (MHz)", color="#E65100")
ax2.set_xlim(0.0, 10.6)
ax2.set_ylim(30, 90)
ax2_r.set_ylim(20, 55)
ax2.grid(True, linestyle=":", alpha=0.55)
ax2.legend(handles=[b1, b2], loc="lower left", fontsize=7.6, framealpha=0.95)

plt.tight_layout()
plt.savefig(os.path.join(FIGS, "plot_noise_cl.png"), dpi=240)
plt.close(fig)

# ==============================================================================
# PLOT 4: 5-Corner Transient Rising Edge & 13-Corner PVT Matrix
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.45), dpi=240)
fig.patch.set_facecolor("white")

# Left: 5-Corner Transient Rising Edge
t_styles = [
    ("NN", "tran_nn.txt", "#1565C0", "-",  2.1, "NN (OS=8.1%, ts=26.6 ns)"),
    ("SS", "tran_SS.txt", "#C62828", "--", 1.6, "SS (OS=7.4%, ts=32.6 ns)"),
    ("FF", "tran_FF.txt", "#2E7D32", "-.", 1.6, "FF (OS=9.7%, ts=23.1 ns)"),
    ("SF", "tran_SF.txt", "#9C27B0", ":",  1.8, "SF (OS=12.0%, PM=56.2°)"),
    ("FS", "tran_FS.txt", "#EF6C00", "-",  1.5, "FS (OS=5.0%, PM=72.8°)"),
]
vin_plotted = False
for crn, fn, col, ls, lw, lbl in t_styles:
    arr = load_ocn(fn, 3)
    t_ns = arr[:, 0] * 1e9
    mask = (t_ns >= 195) & (t_ns <= 265)
    if not vin_plotted:
        ax1.plot(t_ns[mask], arr[mask, 1], color="#607D8B", linestyle="--", linewidth=1.2, label="VINP (0.4→0.8 V)")
        vin_plotted = True
    ax1.plot(t_ns[mask], arr[mask, 2], color=col, linestyle=ls, linewidth=lw, label=lbl)

ax1.axhline(0.8, color="#37474F", linestyle=":", linewidth=0.9)
ax1.axhspan(0.796, 0.804, color="#E8F5E9", alpha=0.65)
ax1.set_title("Đáp ứng quá độ sườn lên qua 5 góc quy trình")
ax1.set_xlabel("Thời gian (ns)")
ax1.set_ylabel("Điện áp $V_{OUT}$ (V)")
ax1.set_xlim(195, 265)
ax1.set_ylim(0.38, 0.87)
ax1.grid(True, linestyle=":", alpha=0.55)
ax1.legend(loc="lower right", fontsize=6.9, framealpha=0.95)

# Right: 13-Corner PVT Matrix (UGBW vs PM scatter/bars)
pvt_labels = [
    "NN 27°", "SS 27°", "FF 27°", "SF 27°", "FS 27°",
    "NN -40°", "NN 85°", "NN 1.08V", "NN 1.32V",
    "SS 1.08/85°", "SS 1.08/-40°", "FF 1.32/-40°", "FF 1.32/85°"
]
pvt_ugbw = [42.71, 33.14, 52.45, 44.07, 38.46, 51.92, 38.01, 42.21, 43.15, 28.60, 39.89, 63.82, 47.61]
pvt_pm   = [65.56, 65.20, 64.31, 56.24, 72.75, 70.69, 62.07, 65.53, 65.62, 61.77, 70.72, 69.05, 61.17]

x = np.arange(len(pvt_labels))
ax2_r = ax2.twinx()
bars = ax2.bar(x, pvt_ugbw, width=0.58, color="#90CAF9", edgecolor="#1565C0", linewidth=0.8, label="UGBW (MHz)")
line, = ax2_r.plot(x, pvt_pm, color="#C62828", marker="o", linewidth=1.8, markersize=4.5, label="Phase Margin (°)")
ax2_r.axhline(60.0, color="#2E7D32", linestyle="--", linewidth=1.0)
ax2_r.axhline(55.0, color="#C62828", linestyle=":", linewidth=0.9)
ax2.set_title("Tổng hợp 13 góc PVT (UGBW & Phase Margin)")
ax2.set_xticks(x)
ax2.set_xticklabels(pvt_labels, fontsize=6.4, rotation=45, ha="right")
ax2.set_ylabel("UGBW (MHz)", color="#1565C0")
ax2_r.set_ylabel("Phase Margin (°)", color="#C62828")
ax2.set_ylim(0, 76)
ax2_r.set_ylim(45, 80)
ax2.grid(True, axis="y", linestyle=":", alpha=0.5)
ax2.legend(handles=[bars, line], loc="upper left", fontsize=7.2, framealpha=0.95)

plt.tight_layout()
plt.savefig(os.path.join(FIGS, "plot_pvt_tran_corners.png"), dpi=240)
plt.close(fig)
print("ALL_4_DETAILED_PLOTS_OK")
