import os
import re
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import EngFormatter

PROJ_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJ_DIR, "data")
FIG_DIR  = os.path.join(PROJ_DIR, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "axes.edgecolor": "#444444",
    "axes.grid": True,
    "grid.alpha": 0.35,
    "grid.linestyle": "--",
    "legend.fontsize": 8.3,
    "figure.dpi": 300,
})

TEAL = "#0E4D64"
BLUE = "#1D70A2"
ORANGE = "#D95F02"
GREEN = "#1B9E77"
PURPLE = "#7570B3"
RED = "#C0392B"

def parse_ocn_table(path):
    """Parse Spectre ocnPrint scientific output into numpy float arrays."""
    rows = []
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            parts = s.split()
            try:
                vals = [float(p) for p in parts]
                rows.append(vals)
            except ValueError:
                continue
    if not rows:
        raise RuntimeError(f"No numeric data parsed from {path}")
    # Keep rows matching the modal column count
    ncols = max(set(len(r) for r in rows), key=lambda k: sum(1 for r in rows if len(r) == k))
    data = np.array([r for r in rows if len(r) == ncols], dtype=float)
    return data

# ==============================================================================
# PLOT 1: DROPOUT / LINE REGULATION & LOAD REGULATION / QUIESCENT CURRENT
# ==============================================================================
def make_plot_dc_reg():
    ln_nn = parse_ocn_table(os.path.join(DATA_DIR, "ldo_line_NN.txt"))
    ln_ss = parse_ocn_table(os.path.join(DATA_DIR, "ldo_line_SS.txt"))
    ln_ff = parse_ocn_table(os.path.join(DATA_DIR, "ldo_line_FF.txt"))
    dp_1m = parse_ocn_table(os.path.join(DATA_DIR, "ldo_drop_il_1.0m.txt"))
    dp_5m = parse_ocn_table(os.path.join(DATA_DIR, "ldo_drop_il_5.0m.txt"))

    ld_nn = parse_ocn_table(os.path.join(DATA_DIR, "ldo_load_NN.txt"))
    ld_ss = parse_ocn_table(os.path.join(DATA_DIR, "ldo_load_SS.txt"))
    ld_ff = parse_ocn_table(os.path.join(DATA_DIR, "ldo_load_FF.txt"))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.3))

    # (a) Dropout & Line Regulation
    ax1.plot(ln_nn[:, 0], ln_nn[:, 1], color=TEAL, lw=2.2, label="NN (IL=10 mA, Vdo=79.7 mV)")
    ax1.plot(ln_ss[:, 0], ln_ss[:, 1], color=RED, lw=1.8, ls="--", label="SS (IL=10 mA, Vdo=123.3 mV)")
    ax1.plot(ln_ff[:, 0], ln_ff[:, 1], color=GREEN, lw=1.8, ls="-.", label="FF (IL=10 mA, Vdo=57.0 mV)")
    ax1.plot(dp_1m[:, 0], dp_1m[:, 1], color=BLUE, lw=1.3, ls=":", label="NN (IL=1 mA, Vdo=8.2 mV)")
    ax1.axvspan(1.10, 1.32, color="#E8F4F8", alpha=0.75, label="Operating VIN [1.10–1.32 V]")
    ax1.axhline(0.900, color="#666666", lw=0.9, ls=":")
    ax1.annotate("Vdo = 79.7 mV\n(NN @ 10 mA)", xy=(0.971, 0.891), xytext=(1.03, 0.815),
                 arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.2),
                 fontsize=8.2, fontweight="bold", color=TEAL,
                 bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=TEAL, alpha=0.9))
    ax1.set_title("(a) Dropout Voltage & Line Regulation (VIN Sweep)")
    ax1.set_xlabel("Input Supply Voltage VIN (V)")
    ax1.set_ylabel("Regulated Output Voltage VOUT (V)")
    ax1.set_xlim(0.80, 1.35)
    ax1.set_ylim(0.75, 0.93)
    ax1.legend(loc="lower right", framealpha=0.92)

    # (b) Load Regulation & IQ
    ax2_r = ax2.twinx()
    ax2.plot(ld_nn[:, 0]*1e3, ld_nn[:, 1]*1e3, color=TEAL, lw=2.2, label="VOUT NN (0.057 mV/mA)")
    ax2.plot(ld_ss[:, 0]*1e3, ld_ss[:, 1]*1e3, color=RED, lw=1.7, ls="--", label="VOUT SS (0.068 mV/mA)")
    ax2.plot(ld_ff[:, 0]*1e3, ld_ff[:, 1]*1e3, color=GREEN, lw=1.7, ls="-.", label="VOUT FF (0.050 mV/mA)")
    iq_nn = (ld_nn[:, 2] - ld_nn[:, 0]) * 1e6
    ax2_r.plot(ld_nn[:, 0]*1e3, iq_nn, color=ORANGE, lw=1.8, ls=":", label="IQ NN (183.8–193.0 µA)")
    ax2.set_title("(b) Load Regulation & Quiescent Current (VIN = 1.2 V)")
    ax2.set_xlabel("Load Current IL (mA)")
    ax2.set_ylabel("Output Voltage VOUT (mV)", color=TEAL)
    ax2_r.set_ylabel("Quiescent Current IQ (µA)", color=ORANGE)
    ax2.set_xlim(0, 10)
    ax2.set_ylim(899.4, 901.0)
    ax2_r.set_ylim(175, 210)
    ax2_r.grid(False)
    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2_r.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="lower left", framealpha=0.92)

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "ldo_plot_dc_reg.png"))
    plt.close()

# ==============================================================================
# PLOT 2: LOOP STABILITY BODE (STB via iprobe across IL = 0..10 mA)
# ==============================================================================
def make_plot_stb():
    loads = [
        ("0.0", "IL = 0 mA (PM = 87.0°)", PURPLE, ":"),
        ("0.1", "IL = 0.1 mA (PM = 67.7°)", ORANGE, "--"),
        ("1.0", "IL = 1 mA (PM = 79.2°)", BLUE, "-."),
        ("5.0", "IL = 5 mA (PM = 84.3°)", GREEN, "-"),
        ("10.0", "IL = 10 mA (PM = 85.1°)", TEAL, "-"),
    ]
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9.6, 5.8), sharex=True)

    for tag, lbl, col, ls in loads:
        d = parse_ocn_table(os.path.join(DATA_DIR, f"ldo_stb_il_{tag}m.txt"))
        freq = d[:, 0]
        mag  = d[:, 1]
        # Spectre stb loopGain starts near +180 deg and drops toward 0 deg -> phase margin is direct phase!
        ph   = d[:, 2]
        # Normalize unwrapped phase so DC starts at +180 deg
        while ph[0] < 90:
            ph = ph + 360.0
        while ph[0] > 270:
            ph = ph - 360.0
        lw = 2.3 if tag == "10.0" else 1.7
        ax1.semilogx(freq, mag, color=col, ls=ls, lw=lw, label=lbl)
        ax2.semilogx(freq, ph,  color=col, ls=ls, lw=lw, label=lbl)

    ax1.axhline(0, color="black", lw=1.0, ls="-")
    ax1.axvline(159e3, color="#666666", lw=1.0, ls=":")
    ax1.text(2.4e5, 32, "fz,ESR = 159 kHz\n(CL=1µF, RESR=1Ω)", fontsize=8.2, color="#444444",
             bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#AAAAAA", alpha=0.93))
    ax1.set_title("LDO Closed-Loop Stability (Spectre STB via iprobe, NN, 27°C, CL = 1 µF, RESR = 1.0 Ω)")
    ax1.set_ylabel("Loop Gain Magnitude (dB)")
    ax1.set_ylim(-30, 92)
    ax1.legend(loc="lower left", ncol=2, framealpha=0.93)

    ax2.axhline(0, color=RED, lw=1.1, ls="--", label="0° Instability Boundary")
    ax2.axhline(60, color=GREEN, lw=0.9, ls=":", label="60° Target PM")
    ax2.axvline(159e3, color="#666666", lw=1.0, ls=":")
    ax2.set_xlabel("Frequency (Hz)")
    ax2.set_ylabel("Loop Phase / Margin (deg)")
    ax2.set_xlim(1, 1e8)
    ax2.set_ylim(-10, 195)
    ax2.annotate("Worst-case light load:\nPM = 67.7° @ 141 kHz", xy=(1.41e5, 67.7), xytext=(5e2, 22),
                 arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.2),
                 fontsize=8.2, fontweight="bold", color=ORANGE,
                 bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=ORANGE, alpha=0.9))
    ax2.annotate("Full load (10 mA):\nPM = 85.1° @ 1.65 MHz", xy=(1.65e6, 85.1), xytext=(4.5e6, 130),
                 arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.2),
                 fontsize=8.2, fontweight="bold", color=TEAL,
                 bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=TEAL, alpha=0.9))

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "ldo_plot_stb_bode.png"))
    plt.close()

# ==============================================================================
# PLOT 3: LOAD TRANSIENT (0.1 mA <-> 10 mA, 5 CORNERS) + PASS GATE VG(t)
# ==============================================================================
def make_plot_load_tran():
    corners = [
        ("NN", TEAL,   "-",  2.2, "NN (ΔV- = -8.90 mV, ΔV+ = +6.13 mV)"),
        ("SS", RED,    "--", 1.7, "SS (ΔV- = -9.23 mV, ΔV+ = +7.24 mV)"),
        ("FF", GREEN,  "-.", 1.7, "FF (ΔV- = -8.26 mV, ΔV+ = +5.17 mV)"),
        ("SF", BLUE,   ":",  1.5, "SF (ΔV- = -8.66 mV, ΔV+ = +5.50 mV)"),
        ("FS", ORANGE, ":",  1.5, "FS (ΔV- = -9.08 mV, ΔV+ = +6.98 mV)"),
    ]
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9.8, 5.6), sharex=True, gridspec_kw={"height_ratios": [1.35, 1]})

    for crn, col, ls, lw, lbl in corners:
        d = parse_ocn_table(os.path.join(DATA_DIR, f"ldo_ltran_{crn}.txt"))
        t_us = d[:, 0] * 1e6
        vout = d[:, 1] * 1e3
        vg   = d[:, 2]
        ax1.plot(t_us, vout, color=col, ls=ls, lw=lw, label=lbl)
        if crn in ("NN", "SS", "FF"):
            ax2.plot(t_us, vg, color=col, ls=ls, lw=lw, label=f"VG ({crn})")

    ax1.axhline(900.0, color="#666666", lw=0.9, ls=":")
    ax1.set_title("Load Transient Response (IL: 0.1 mA ↔ 10 mA, tr = tf = 100 ns, 5 Corners)")
    ax1.set_ylabel("Output Voltage VOUT (mV)")
    ax1.set_ylim(888, 911)
    ax1.legend(loc="upper right", fontsize=8.0, framealpha=0.92)
    ax1.annotate("Undershoot = -8.90 mV\n(0.99% of 0.9 V)", xy=(5.1, 891.2), xytext=(9.0, 890.0),
                 arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.2),
                 fontsize=8.2, fontweight="bold", color=TEAL,
                 bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=TEAL, alpha=0.9))
    ax1.annotate("Overshoot = +6.13 mV\n(0.68% of 0.9 V)", xy=(30.2, 906.8), xytext=(14.5, 905.2),
                 arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.2),
                 fontsize=8.2, fontweight="bold", color=TEAL,
                 bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=TEAL, alpha=0.92))

    ax2.set_xlabel("Time (µs)")
    ax2.set_ylabel("Pass Gate Voltage VG (V)")
    ax2.set_xlim(0, 55)
    ax2.set_ylim(0.45, 1.12)
    ax2.legend(loc="lower right", ncol=3, framealpha=0.93)
    ax2.text(14.5, 0.72, "IL = 10 mA (Heavy Load)", fontsize=8.5, color="#333333", fontweight="bold")
    ax2.text(38.0, 0.86, "IL = 0.1 mA (Light Load)", fontsize=8.5, color="#333333", fontweight="bold")

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "ldo_plot_load_tran.png"))
    plt.close()

# ==============================================================================
# PLOT 4: LINE TRANSIENT & PSRR SPECTRUM
# ==============================================================================
def make_plot_line_psrr():
    vt = parse_ocn_table(os.path.join(DATA_DIR, "ldo_vtran_NN.txt"))
    p_01 = parse_ocn_table(os.path.join(DATA_DIR, "ldo_psrr_il_0.1m.txt"))
    p_1  = parse_ocn_table(os.path.join(DATA_DIR, "ldo_psrr_il_1.0m.txt"))
    p_10 = parse_ocn_table(os.path.join(DATA_DIR, "ldo_psrr_il_10.0m.txt"))
    p_ss = parse_ocn_table(os.path.join(DATA_DIR, "ldo_psrr_SS_10m.txt"))
    p_ff = parse_ocn_table(os.path.join(DATA_DIR, "ldo_psrr_FF_10m.txt"))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.3))

    # (a) Line transient
    ax1_r = ax1.twinx()
    ax1.plot(vt[:, 0]*1e6, vt[:, 2]*1e3, color=TEAL, lw=2.1, label="VOUT (mV)")
    ax1_r.plot(vt[:, 0]*1e6, vt[:, 1], color=ORANGE, lw=1.4, ls="--", alpha=0.85, label="VIN Step (1.10 ↔ 1.32 V)")
    ax1.set_title("(a) Line Transient (VIN: 1.10 ↔ 1.32 V, tr = tf = 1 µs)")
    ax1.set_xlabel("Time (µs)")
    ax1.set_ylabel("Output Voltage VOUT (mV)", color=TEAL)
    ax1_r.set_ylabel("Input Voltage VIN (V)", color=ORANGE)
    ax1.set_xlim(0, 55)
    ax1.set_ylim(897.5, 902.5)
    ax1_r.set_ylim(1.02, 1.42)
    ax1_r.grid(False)
    ax1.annotate("+1.13 mV", xy=(5.6, 901.39), xytext=(10.5, 901.7),
                 arrowprops=dict(arrowstyle="->", color=TEAL), fontsize=8.3, fontweight="bold", color=TEAL)
    ax1.annotate("-1.41 mV", xy=(30.6, 898.41), xytext=(35.5, 898.1),
                 arrowprops=dict(arrowstyle="->", color=TEAL), fontsize=8.3, fontweight="bold", color=TEAL)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax1_r.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="lower left", framealpha=0.92)

    # (b) PSRR vs Frequency
    ax2.semilogx(p_10[:, 0], p_10[:, 1], color=TEAL,   lw=2.2, label="NN, IL = 10 mA (54.7 dB @1kHz)")
    ax2.semilogx(p_1[:, 0],  p_1[:, 1],  color=BLUE,   lw=1.7, ls="-.", label="NN, IL = 1 mA (55.3 dB @1kHz)")
    ax2.semilogx(p_01[:, 0], p_01[:, 1], color=PURPLE, lw=1.6, ls=":",  label="NN, IL = 0.1 mA (55.3 dB @1kHz)")
    ax2.semilogx(p_ss[:, 0], p_ss[:, 1], color=RED,    lw=1.6, ls="--", label="SS, IL = 10 mA (51.6 dB @1kHz)")
    ax2.semilogx(p_ff[:, 0], p_ff[:, 1], color=GREEN,  lw=1.6, ls="--", label="FF, IL = 10 mA (55.3 dB @1kHz)")
    ax2.set_title("(b) Power Supply Rejection Ratio (PSRR vs Frequency)")
    ax2.set_xlabel("Frequency (Hz)")
    ax2.set_ylabel("PSRR (dB)")
    ax2.set_xlim(10, 1e8)
    ax2.set_ylim(18, 62)
    ax2.annotate("48.1 dB @ 100 kHz", xy=(1e5, 48.13), xytext=(2.5e3, 35),
                 arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.2),
                 fontsize=8.2, fontweight="bold", color=TEAL,
                 bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=TEAL, alpha=0.9))
    ax2.legend(loc="lower left", fontsize=7.8, framealpha=0.92)

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "ldo_plot_line_tran_psrr.png"))
    plt.close()

# ==============================================================================
# PLOT 5: OUTPUT NOISE SPECTRUM & 13-CORNER PVT MATRIX SUMMARY
# ==============================================================================
def make_plot_noise_pvt():
    ns = parse_ocn_table(os.path.join(DATA_DIR, "ldo_noise_nn.txt"))

    # Parse 13-corner PVT results from ldo_pvt13.log
    pvt_labels, pvt_vout, pvt_pm, pvt_lg = [], [], [], []
    pat = re.compile(r"PVT\s+(\S+)\s+VIN=([\d.]+)V\s+T=\s*(-?\d+)C\s+\|\s+VOUT=([\d.]+)V.*LG=\s*([\d.]+)dB.*PM=\s*([\d.]+)deg")
    with open(os.path.join(DATA_DIR, "ldo_pvt13.log"), "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            m = pat.search(line)
            if m:
                crn, vin, temp, vo, lg, pm = m.groups()
                pvt_labels.append(f"{crn}\n{vin}V\n{temp}°C")
                pvt_vout.append(float(vo) * 1e3)
                pvt_lg.append(float(lg))
                pvt_pm.append(float(pm))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.4), gridspec_kw={"width_ratios": [1.0, 1.25]})

    # (a) Output Noise Spectrum
    ax1.loglog(ns[:, 0], ns[:, 1]*1e9, color=TEAL, lw=2.2, label="Output Noise (NN, 10 mA)")
    ax1.fill_between(ns[:, 0], ns[:, 1]*1e9, 10, color="#CFE8F3", alpha=0.35)
    ax1.set_title("(a) Output Noise Spectral Density (10 Hz – 10 MHz)")
    ax1.set_xlabel("Frequency (Hz)")
    ax1.set_ylabel("Output Noise Density (nV/√Hz)")
    ax1.set_xlim(10, 1e7)
    ax1.set_ylim(15, 5000)
    txt = ("Integrated RMS Output Noise:\n"
           "• 10 Hz – 100 kHz: 24.66 µVrms\n"
           "• 10 Hz – 10 MHz : 51.49 µVrms\n"
           "Top Contributors:\n"
           "• M1/M2 thermal: 33.8%\n"
           "• R1/R2 thermal: 23.7%\n"
           "• M3/M4 1/f + th: 37.8%")
    ax1.text(0.42, 0.56, txt, transform=ax1.transAxes, fontsize=7.9,
             bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=TEAL, alpha=0.93))
    ax1.legend(loc="lower left", framealpha=0.92)

    # (b) 13-Corner PVT Matrix (PM & VOUT)
    x = np.arange(len(pvt_labels))
    bars = ax2.bar(x, pvt_pm, width=0.62, color=BLUE, alpha=0.85, edgecolor=TEAL, label="Phase Margin (deg)")
    ax2.axhline(60.0, color=RED, lw=1.1, ls="--", label="Target PM ≥ 60°")
    ax2_r = ax2.twinx()
    ax2_r.plot(x, pvt_vout, color=ORANGE, marker="o", ms=5.0, lw=1.8, label="VOUT (mV)")
    ax2.set_title("(b) 13-Corner PVT Robustness Matrix (IL = 10 mA)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(pvt_labels, fontsize=6.6)
    ax2.set_ylabel("Phase Margin (deg)", color=BLUE)
    ax2_r.set_ylabel("Regulated VOUT (mV)", color=ORANGE)
    ax2.set_ylim(0, 102)
    ax2_r.set_ylim(898.0, 901.5)
    ax2_r.grid(False)
    for b, val in zip(bars, pvt_pm):
        ax2.text(b.get_x() + b.get_width()/2, val + 1.5, f"{val:.1f}°", ha="center", va="bottom", fontsize=6.4, color=TEAL)
    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2_r.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="lower left", fontsize=7.6, framealpha=0.92)

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "ldo_plot_noise_pvt.png"))
    plt.close()

if __name__ == "__main__":
    make_plot_dc_reg()
    make_plot_stb()
    make_plot_load_tran()
    make_plot_line_psrr()
    make_plot_noise_pvt()
    print("ALL_5_LDO_PLOTS_GENERATED_OK")
