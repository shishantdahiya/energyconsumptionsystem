"""
Energy Consumption Monitor
===========================
Numerical Methods Mini Project — Simpson's Rule Integration

How to run:
    pip install numpy matplotlib
    python main.py
"""

import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

def simpsons_rule(power, h):
    """
    Composite Simpson's Rule:
      ∫P dt ≈ (h/3) × [P0 + 4P1 + 2P2 + 4P3 + ... + 4P(n-2) + P(n-1)]
    Needs an ODD number of data points.
    Returns energy in Wh and the coefficient list.
    """
    n = len(power)
    c = np.ones(n)
    c[1:-1:2] = 4   # odd  indices → ×4
    c[2:-2:2] = 2   # even indices → ×2
    return (h / 3.0) * float(np.dot(c, power)), c.tolist()


def trapezoidal_rule(power, h):
    """Fallback when point count is even."""
    c = [1.0] + [2.0] * (len(power) - 2) + [1.0]
    return float(np.trapezoid(power, dx=h)), c


def calculate(power_values, h, rate):
    """
    Full analysis. Returns a plain dict with every number the UI needs.
    power_values : list of floats (Watts)
    h            : time step in hours
    rate         : tariff ₹/kWh
    """
    data = np.array(power_values, dtype=float)
    data = np.maximum(data, 0)          # no negatives
    n    = len(data)
    t    = np.arange(n) * h             # time axis

    # --- integration ---
    if n >= 3 and n % 2 != 0:
        wh, coeffs = simpsons_rule(data, h)
        method = "Simpson's Rule"
    else:
        wh, coeffs = trapezoidal_rule(data, h)
        method = "Trapezoidal Rule"

    kwh      = wh / 1000.0
    duration = float(t[-1]) if n > 1 else h

    # cumulative kWh at each step
    cum = np.zeros(n)
    for i in range(1, n):
        cum[i] = float(np.trapezoid(data[:i+1], dx=h)) / 1000.0

    return {
        "wh":         round(wh, 3),
        "kwh":        round(kwh, 6),
        "cost":       round(kwh * rate, 2),
        "method":     method,
        "coeffs":     coeffs,
        "peak_w":     round(float(data.max()), 1),
        "peak_t":     round(float(t[data.argmax()]), 2),
        "avg_w":      round(float(data.mean()), 1),
        "min_w":      round(float(data.min()), 1),
        "duration":   round(duration, 2),
        "times":      t,
        "power":      data,
        "cumulative": cum,
    }


# ──────────────────────────────────────────────────────────────────
#  SAMPLE DATA
# ──────────────────────────────────────────────────────────────────

PRESETS = {
    "Home (24 h)":       {"h": 1.0, "data": [210,180,160,140,155,300,520,680,620,580,540,490,510,470,490,630,750,820,790,710,650,480,310,230,210]},
    "Office (8 h)":      {"h": 1.0, "data": [450,620,810,870,840,760,680,580,450]},
    "Server Room (6 h)": {"h": 0.5, "data": [1200,1250,1230,1280,1350,1420,1380,1300,1260,1240,1220,1200,1210]},
    "EV Charging (5 h)": {"h": 0.5, "data": [0,1800,3600,7200,7100,6800,5400,3200,1200,400,100]},
    "Factory (8 h)":     {"h": 1.0, "data": [3200,5800,8400,9100,8900,8700,7200,4100,3200]},
}


# ──────────────────────────────────────────────────────────────────
#  UI
# ──────────────────────────────────────────────────────────────────

BG     = "#0f172a"   # dark navy
CARD   = "#1e293b"   # card
LINE   = "#334155"   # border
BLUE   = "#38bdf8"   # primary accent
GREEN  = "#4ade80"   # success
YELLOW = "#fbbf24"   # warning / cost
RED    = "#f87171"   # peak
PURPLE = "#c084fc"   # method
WHITE  = "#f1f5f9"   # text
GREY   = "#94a3b8"   # muted text

FONT     = "Helvetica"
BIG      = (FONT, 22, "bold")
MED      = (FONT, 12, "bold")
NORMAL   = (FONT, 10)
SMALL    = (FONT,  9)
TINY     = (FONT,  8)


class App:
    def __init__(self, root):
        self.root = root
        root.title("Energy Consumption Monitor")
        root.configure(bg=BG)
        root.geometry("1100x700")
        root.minsize(900, 600)

        self.result = None

        self._build()
        self.preset_var.set("Office (8 h)")   # this will trigger the load via trace

    # ── layout ────────────────────────────────────────────────────

    def _build(self):
        # ── top bar ──────────────────────────────────
        top = tk.Frame(self.root, bg=CARD, height=52)
        top.pack(fill="x")
        top.pack_propagate(False)
        tk.Label(top, text="⚡ Energy Consumption Monitor",
                 font=(FONT, 14, "bold"), bg=CARD, fg=BLUE).pack(side="left", padx=20, pady=14)
        tk.Label(top, text="Numerical Methods — Simpson's Rule",
                 font=SMALL, bg=CARD, fg=GREY).pack(side="left", pady=14)
        tk.Frame(self.root, bg=LINE, height=1).pack(fill="x")

        # ── two columns ──────────────────────────────
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=16, pady=12)

        # LEFT  (fixed 300 px)
        left = tk.Frame(body, bg=BG, width=300)
        left.pack(side="left", fill="y", padx=(0, 12))
        left.pack_propagate(False)
        self._build_left(left)

        # RIGHT
        right = tk.Frame(body, bg=BG)
        right.pack(side="left", fill="both", expand=True)
        self._build_right(right)

    # ── left panel ────────────────────────────────────────────────

    def _build_left(self, p):
        # preset
        self._card_title(p, "PRESET")
        self.preset_var = tk.StringVar(value="Office (8 h)")
        self.preset_combo = ttk.Combobox(p, textvariable=self.preset_var,
                     values=list(PRESETS.keys()),
                     state="readonly", font=NORMAL, width=26
                     )
        self.preset_combo.pack(fill="x", pady=(0, 4))
        self.preset_var.trace_add("write", lambda *args: self._on_on_load_preset())

        tk.Frame(p, bg=LINE, height=1).pack(fill="x", pady=10)

        # settings
        self._card_title(p, "SETTINGS")
        self.h_var    = tk.StringVar(value="1.0")
        self.rate_var = tk.StringVar(value="8.0")
        self.n_var    = tk.StringVar(value="9")
        self._row(p, "Time step h (hours):", self.h_var)
        self._row(p, "Tariff (₹ / kWh):",    self.rate_var)
        self._row(p, "Number of readings (N):", self.n_var)
        
        # Time span preview
        self.span_label = tk.Label(p, text="Time span: 8.0 hours", 
                                   font=SMALL, bg=BG, fg=GREY)
        self.span_label.pack(anchor="w", pady=(4, 0))
        
        # Update time span when h or N changes
        self.h_var.trace_add("write", lambda *args: self._update_time_span())
        self.n_var.trace_add("write", lambda *args: self._update_time_span())

        tk.Frame(p, bg=LINE, height=1).pack(fill="x", pady=10)

        # data input
        self._card_title(p, "POWER READINGS (Watts)  — one per line")
        self.text_input = tk.Text(p, height=14, font=NORMAL,
                                  bg=CARD, fg=WHITE,
                                  insertbackground=WHITE,
                                  relief="flat",
                                  highlightbackground=LINE,
                                  highlightthickness=1,
                                  padx=8, pady=6)
        self.text_input.pack(fill="x", pady=(0, 6))

        tk.Frame(p, bg=LINE, height=1).pack(fill="x", pady=6)

        self._btn(p, "▶  CALCULATE",  self._on_calculate, GREEN)
        self._btn(p, "⟳  Generate Random Data", self._on_random,   CARD)

    def _card_title(self, parent, text):
        tk.Label(parent, text=text, font=TINY,
                 bg=BG, fg=GREY).pack(anchor="w", pady=(4, 2))

    def _row(self, parent, label, var):
        f = tk.Frame(parent, bg=BG)
        f.pack(fill="x", pady=2)
        tk.Label(f, text=label, font=SMALL, bg=BG, fg=GREY,
                 width=22, anchor="w").pack(side="left")
        tk.Entry(f, textvariable=var, font=NORMAL,
                 bg=CARD, fg=WHITE, insertbackground=WHITE,
                 relief="flat", highlightbackground=LINE,
                 highlightthickness=1, width=8).pack(side="left", padx=(4, 0))

    def _btn(self, parent, text, cmd, color):
        fg = BG if color not in (CARD,) else GREY
        tk.Button(parent, text=text, command=cmd,
                  font=MED, bg=color, fg=fg,
                  relief="flat", bd=0, pady=7, cursor="hand2",
                  activebackground=LINE, activeforeground=WHITE
                  ).pack(fill="x", pady=3)

    # ── right panel ───────────────────────────────────────────────

    def _build_right(self, p):
        # metric cards
        cards = tk.Frame(p, bg=BG)
        cards.pack(fill="x", pady=(0, 10))

        self.lbl_kwh    = self._metric(cards, "Total Energy",  "—", "kWh",  BLUE)
        self.lbl_cost   = self._metric(cards, "Est. Cost",     "—", "₹",    YELLOW)
        self.lbl_peak   = self._metric(cards, "Peak Power",    "—", "W",    RED)
        self.lbl_avg    = self._metric(cards, "Avg Power",     "—", "W",    GREEN)
        self.lbl_duration = self._metric(cards, "Duration",     "—", "h",    PURPLE)
        self.lbl_method = self._metric(cards, "Method",        "—", "",     PURPLE)

        # chart
        self.fig, (self.ax1, self.ax2) = plt.subplots(
            1, 2, figsize=(8, 3.8), facecolor=CARD)
        self.fig.subplots_adjust(left=0.09, right=0.97, top=0.87, bottom=0.14, wspace=0.38)
        for ax in (self.ax1, self.ax2):
            ax.set_facecolor(CARD)
            ax.tick_params(colors=GREY, labelsize=8)
            ax.xaxis.label.set_color(GREY)
            ax.yaxis.label.set_color(GREY)
            ax.title.set_color(WHITE)
            for sp in ax.spines.values():
                sp.set_edgecolor(LINE)
            ax.grid(True, color=LINE, lw=0.5, ls="--")

        self.canvas = FigureCanvasTkAgg(self.fig, master=p)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # formula label at bottom
        self.formula_lbl = tk.Label(p,
            text="Enter power readings on the left and press CALCULATE",
            font=SMALL, bg=BG, fg=GREY, pady=4)
        self.formula_lbl.pack(anchor="w")

    def _metric(self, parent, title, value, unit, color):
        f = tk.Frame(parent, bg=CARD,
                     highlightbackground=LINE, highlightthickness=1)
        f.pack(side="left", fill="both", expand=True, padx=3)
        tk.Label(f, text=title, font=TINY, bg=CARD, fg=GREY).pack(anchor="w", padx=10, pady=(8,0))
        row = tk.Frame(f, bg=CARD)
        row.pack(anchor="w", padx=10, pady=(0, 8))
        lbl = tk.Label(row, text=value, font=BIG, bg=CARD, fg=color)
        lbl.pack(side="left")
        if unit:
            tk.Label(row, text=" "+unit, font=SMALL, bg=CARD, fg=GREY
                     ).pack(side="left", anchor="s", pady=(6,0))
        return lbl   # return so we can update it later

    # ── actions ───────────────────────────────────────────────────

    def _update_time_span(self):
        """Update the time span preview label based on h and N values."""
        try:
            h = float(self.h_var.get())
            n = int(self.n_var.get())
            if n >= 1 and h > 0:
                span = (n - 1) * h
                self.span_label.config(text=f"Time span: {span:.1f} hours")
            else:
                self.span_label.config(text="Time span: invalid")
        except ValueError:
            self.span_label.config(text="Time span: invalid input")

    def _on_on_load_preset(self):
        name = self.preset_var.get()
        p = PRESETS[name]
        self.h_var.set(str(p["h"]))
        self.text_input.delete("1.0", tk.END)
        self.text_input.insert(tk.END, "\n".join(str(v) for v in p["data"]))

    def _on_random(self):
        try:
            n = int(self.n_var.get())
            if n < 3:
                n = 3
                self.n_var.set("3")
        except ValueError:
            n = 9
            self.n_var.set("9")
        base = 500
        vals = [max(0, int(base + np.random.normal(0, base * 0.3))) for _ in range(n)]
        self.text_input.delete("1.0", tk.END)
        self.text_input.insert(tk.END, "\n".join(str(v) for v in vals))

    def _on_calculate(self):
        # --- read inputs ---
        raw = self.text_input.get("1.0", tk.END).strip()
        if not raw:
            messagebox.showerror("Error", "Please enter some power readings first.")
            return

        values = []
        for line in raw.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                values.append(float(line))
            except ValueError:
                messagebox.showerror("Error", f'"{line}" is not a valid number.')
                return

        if len(values) < 3:
            messagebox.showerror("Error", "Need at least 3 power readings.")
            return

        try:
            h    = float(self.h_var.get())
            rate = float(self.rate_var.get())
            if h <= 0 or rate <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Time step and tariff must be positive numbers.")
            return

        # --- calculate ---
        try:
            r = calculate(values, h, rate)
            self.result = r
        except Exception as e:
            messagebox.showerror("Error", f"Calculation failed: {str(e)}")
            return

        # --- update metric cards ---
        self.lbl_kwh.config(   text=f"{r['kwh']:.4f}")
        self.lbl_cost.config(  text=f"{r['cost']:.2f}")
        self.lbl_peak.config(  text=f"{r['peak_w']:.0f}")
        self.lbl_avg.config(   text=f"{r['avg_w']:.0f}")
        self.lbl_duration.config(text=f"{r['duration']:.2f}")
        method_short = "Simpson's" if "Simpson" in r["method"] else "Trapezoidal"
        self.lbl_method.config(text=method_short)

        # --- draw charts ---
        try:
            self._draw_charts(r)
        except Exception as e:
            messagebox.showerror("Error", f"Chart drawing failed: {str(e)}")
            return

        # --- update formula label ---
        n = len(r["coeffs"])
        coeff_str = " + ".join(
            f"{int(c)}×P{i}" for i, c in enumerate(r["coeffs"][:5])
        ) + (" + ..." if n > 5 else "")
        self.formula_lbl.config(
            text=f"{r['method']}:   E = (h/3) × [{coeff_str}]   =   {r['wh']:.2f} Wh = {r['kwh']:.4f} kWh",
            fg=BLUE
        )

    def _draw_charts(self, r):
        ax1, ax2 = self.ax1, self.ax2
        ax1.cla(); ax2.cla()

        # re-apply style after cla()
        for ax in (ax1, ax2):
            ax.set_facecolor(CARD)
            ax.tick_params(colors=GREY, labelsize=8)
            ax.xaxis.label.set_color(GREY)
            ax.yaxis.label.set_color(GREY)
            ax.title.set_color(WHITE)
            for sp in ax.spines.values():
                sp.set_edgecolor(LINE)
            ax.grid(True, color=LINE, lw=0.5, ls="--")

        t = r["times"]
        p = r["power"]

        # ── left: Power vs Time ───────────────────────────────────
        ax1.fill_between(t, p, alpha=0.18, color=BLUE)
        ax1.plot(t, p, color=BLUE, lw=2, marker="o", ms=5, zorder=3, label="Power (W)")
        ax1.axhline(r["avg_w"], color=YELLOW, lw=1.3, ls="--",
                    label=f"Avg = {r['avg_w']:.0f} W")
        ax1.axvline(r["peak_t"], color=RED, lw=1.3, ls=":",
                    label=f"Peak @ {r['peak_t']}h")
        ax1.set_title("Power vs Time", fontsize=10, pad=6)
        ax1.set_xlabel("Time (h)")
        ax1.set_ylabel("Power (W)")
        ax1.legend(fontsize=7, facecolor=CARD, edgecolor=LINE, labelcolor=WHITE)

        # annotate peak
        idx = int(np.argmax(p))
        ax1.annotate(f"{r['peak_w']:.0f} W",
                     xy=(t[idx], p[idx]),
                     xytext=(6, 6), textcoords="offset points",
                     fontsize=7.5, color=RED)

        # ── right: Cumulative Energy ─────────────────────────────
        ax2.fill_between(t, r["cumulative"], alpha=0.2, color=GREEN)
        ax2.plot(t, r["cumulative"], color=GREEN, lw=2, marker="s", ms=4)
        ax2.set_title(f"Cumulative Energy  [{r['kwh']:.4f} kWh total]",
                      fontsize=10, pad=6)
        ax2.set_xlabel("Time (h)")
        ax2.set_ylabel("Energy (kWh)")

        # show the Simpson's coefficients as bar colours on right chart
        coeff_arr = np.array(r["coeffs"])
        bar_colors = [GREEN if c == 4 else YELLOW if c == 2 else BLUE for c in coeff_arr]
        # mini bar chart overlayed on a twin axis
        ax2b = ax2.twinx()
        ax2b.bar(t, coeff_arr, width=max(t[1]-t[0] if len(t)>1 else 1, 0.3)*0.5,
                 color=bar_colors, alpha=0.35, zorder=0)
        ax2b.set_ylabel("Coeff", fontsize=7, color=GREY)
        ax2b.tick_params(colors=GREY, labelsize=7)
        ax2b.set_ylim(0, 8)
        for sp in ax2b.spines.values():
            sp.set_edgecolor(LINE)

        self.fig.suptitle("Energy Analysis", color=WHITE, fontsize=11, y=0.97)
        self.canvas.draw()


# ──────────────────────────────────────────────────────────────────
#  ENTRY POINT
# ──────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
