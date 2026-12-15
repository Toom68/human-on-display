#!/usr/bin/env python3
"""
Human on Display — 2D Visual Host Simulator (Worker W10)

Renders the 914 x 610 mm D5 landscape artwork, 5 revision-differentiated eyes,
heart + tightening ribcage, ticking ratchet, out-of-phase inflating lungs,
pipe highway with pulsing supply, 3-depth gear sub-trains, straining throat,
top-down mmWave radar room view with live gaze rays, and live telemetry charts.

Usage:
  Interactive:  python3 simulator/sim.py
  Headless demo: python3 simulator/sim.py --demo-out simulator/demo_output
"""

from __future__ import annotations

import argparse
import math
from collections import deque
from pathlib import Path
from typing import List, Optional

import matplotlib
import numpy as np

from behaviour_engine import HostBehaviourEngine, SimPerson, SimSnapshot, clamp, load_config


def gear_polygon(cx: float, cy: float, r: float, teeth: int, rot: float, tooth_frac: float = 0.18) -> np.ndarray:
    pts = []
    n = teeth * 4
    for i in range(n):
        ang = rot + (2.0 * math.pi * i) / n
        mod4 = i % 4
        rad = r * (1.0 + tooth_frac) if mod4 in (1, 2) else r * (1.0 - tooth_frac * 0.5)
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    return np.array(pts)


class BoardRenderer:
    def __init__(self, engine: HostBehaviourEngine, interactive: bool = True):
        import matplotlib.pyplot as plt
        from matplotlib.gridspec import GridSpec

        self.plt = plt
        self.engine = engine
        self.interactive = interactive

        self.fig = plt.figure(figsize=(15.5, 9.2), facecolor="#11100e")
        gs = GridSpec(2, 2, figure=self.fig, width_ratios=[1.85, 1.0], height_ratios=[1.85, 1.0],
                      wspace=0.14, hspace=0.22, left=0.03, right=0.98, top=0.93, bottom=0.06)

        self.ax_board = self.fig.add_subplot(gs[0, 0])
        self.ax_radar = self.fig.add_subplot(gs[0, 1])
        self.ax_tele = self.fig.add_subplot(gs[1, :])

        self.hist_t: deque = deque(maxlen=260)
        self.hist_th: deque = deque(maxlen=260)
        self.hist_tr: deque = deque(maxlen=260)
        self.hist_tg: deque = deque(maxlen=260)
        self.hist_tl: deque = deque(maxlen=260)
        self.hist_bpm: deque = deque(maxlen=260)
        self.hist_l1: deque = deque(maxlen=260)
        self.hist_l2: deque = deque(maxlen=260)

        # Static gear field clusters (x, y, radius, teeth, sub_train_idx: 0=A, 1=B, 2=C, -1=jammed)
        self.gears = [
            # Sub-Train A (Heart/Escapement)
            (130, 140, 32, 12, 0), (210, 120, 24, 10, 0), (300, 180, 40, 15, 0),
            (110, 310, 30, 12, 0), (240, 355, 22, 10, 0),
            # Sub-Train B (Eye/REV4 & Worm)
            (610, 110, 32, 12, 1), (730, 140, 28, 12, 1), (680, 240, 26, 10, 1),
            (840, 260, 24, 10, 1), (560, 210, 28, 12, 1),
            # Sub-Train C (Lower Machinery & Cam-Tapper)
            (290, 500, 28, 12, 2), (470, 480, 30, 12, 2), (560, 350, 26, 10, 2),
            (655, 510, 22, 10, 2), (830, 420, 28, 12, 2),
            # Static flesh-jammed dead gears (cost-free horror texture)
            (260, 390, 30, 12, -1), (700, 210, 26, 12, -1),
        ]

        # Interactive state
        self.people: List[SimPerson] = [SimPerson(0.0, 1400.0, 0.0, "P1")]
        self.paused = False
        self._last_mouse_xy = (0.0, 1400.0)

        if interactive:
            self.fig.canvas.mpl_connect("motion_notify_event", self._on_mouse_move)
            self.fig.canvas.mpl_connect("button_press_event", self._on_click)
            self.fig.canvas.mpl_connect("key_press_event", self._on_key)

    def _on_mouse_move(self, event):
        if event.inaxes != self.ax_radar or event.xdata is None or event.ydata is None:
            return
        nx, ny = float(event.xdata), float(event.ydata)
        if ny < 150.0 or ny > 3500.0:
            return
        dx = nx - self._last_mouse_xy[0]
        dy = ny - self._last_mouse_xy[1]
        spd = math.hypot(dx, dy) * 2.5  # approx cm/s
        self._last_mouse_xy = (nx, ny)
        if len(self.people) == 0:
            self.people.append(SimPerson(nx, ny, spd, "P1"))
        else:
            self.people[0] = SimPerson(nx, ny, spd, "P1")

    def _on_click(self, event):
        if event.inaxes != self.ax_radar or event.xdata is None or event.ydata is None:
            return
        if len(self.people) < 2:
            self.people.append(SimPerson(float(event.xdata), float(event.ydata), 5.0, "P2"))
        else:
            self.people.pop()

    def _on_key(self, event):
        if event.key == "t":
            self.engine.trigger_takeover()
        elif event.key == "c":
            self.people.clear()
        elif event.key == "s" and self.people:
            self.people[0].speed_cms = 85.0
        elif event.key == " ":
            self.paused = not self.paused

    def record_history(self, snap: SimSnapshot) -> None:
        self.hist_t.append(snap.sim_time_s)
        self.hist_th.append(snap.tension_heart)
        self.hist_tr.append(snap.tension_ratchet)
        self.hist_tg.append(snap.tension_gears)
        self.hist_tl.append(snap.tension_lungs)
        self.hist_bpm.append(snap.heart_bpm)
        self.hist_l1.append(snap.lung1_inflate)
        self.hist_l2.append(snap.lung2_inflate)

    def draw(self, snap: SimSnapshot) -> None:
        from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle, Wedge

        state_colors = {
            "IDLE": "#6aa876",
            "DEEP_IDLE": "#526066",
            "STARTLE": "#f5b041",
            "TENSE": "#e74c3c",
            "RECOVER": "#5dade2",
        }
        scol = state_colors.get(snap.state, "#cccccc")

        self.fig.suptitle(
            f"HUMAN ON DISPLAY — W10 Behaviour Simulator   |   STATE: {snap.state}   "
            f"|   TAKEOVER: {snap.takeover_phase}   |   HR: {snap.heart_bpm:5.1f} bpm   "
            f"|   LUNGS: {snap.lung_bpm:4.1f} bpm   |   HAB: {snap.habituation:.2f}",
            color=scol if snap.takeover_phase == "INACTIVE" else "#ff55aa",
            fontsize=11.5, fontweight="bold", family="monospace",
        )

        # ====================================================================
        # PANEL A: 914 x 610 mm D5 LANDSCAPE BOARD
        # ====================================================================
        ax = self.ax_board
        ax.clear()
        ax.set_facecolor("#1a1612")
        ax.set_xlim(-22, 936)
        ax.set_ylim(632, -22)  # invert Y so (0,0) is top-left like d5.py
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])

        # Wood-look Kmart poster frame + matte-black interior
        ax.add_patch(Rectangle((-18, -18), 950, 646, facecolor="#3b2618", edgecolor="#090705", lw=2.5))
        ax.add_patch(Rectangle((0, 0), 914, 610, facecolor="#1d1915", edgecolor="#0c0a08", lw=2.0))

        # Dark inlet cavities (hidden eye lives at 440, 330)
        for cx, cy, w, h in [(440, 330, 82, 58), (865, 300, 56, 74), (490, 120, 68, 42)]:
            ax.add_patch(Ellipse((cx, cy), w, h, facecolor="#090807", edgecolor="#2a241e", lw=1.0))

        # Gear field (Sub-Trains A, B, C + static jammed gears)
        for gx, gy, gr, gt, sub in self.gears:
            if sub == -1:
                rot = 0.4
                col = "#4a3832"
                edge = "#6d1b1b"
            else:
                rot = snap.gear_angles[sub] * (1.0 if (gx % 2 == 0) else -1.0)
                col = ["#746d63", "#645f57", "#5c574f"][sub]
                edge = "#e67e22" if (sub == 2 and snap.gear_c_stalled) else "#12100e"
            poly = gear_polygon(gx, gy, gr, gt, rot)
            ax.add_patch(Polygon(poly, closed=True, facecolor=col, edgecolor=edge, lw=1.0, alpha=0.88))
            ax.add_patch(Circle((gx, gy), gr * 0.24, facecolor="#1b1814", edgecolor="#0d0b09", lw=0.8))
            if sub == -1:
                # Flesh + blood choking the jammed gear
                ax.add_patch(Ellipse((gx + 3, gy + 4), gr * 1.15, gr * 0.72, facecolor="#7b241c", alpha=0.65))

        # Pipe Highway (paired thick clear mains: supply y=365 bright red pulsing, return y=392 dark)
        ax.plot([70, 865], [365, 365], color="#14100d", lw=10, solid_capstyle="butt")
        ax.plot([70, 865], [365, 365], color="#c0392b", lw=6.0, alpha=0.75)
        ax.plot([70, 865], [392, 392], color="#14100d", lw=10, solid_capstyle="butt")
        ax.plot([70, 865], [392, 392], color="#5c2231", lw=5.5, alpha=0.75)
        # Moving peristaltic pulse beads along supply main
        for k in range(7):
            px = 80 + ((k / 7.0 + snap.pipe_pulse_phase) % 1.0) * 775.0
            ax.plot([px, px + 18], [365, 365], color="#ff7766", lw=3.6, alpha=0.9)
        for cxp in range(130, 860, 105):
            ax.add_patch(Rectangle((cxp - 4, 357), 8, 43, facecolor="#3f3a34", edgecolor="#111", lw=0.7))

        # Throat artery closed valve wheel (770, 300)
        ax.plot([770, 770, 825], [365, 300, 210], color="#5c2231", lw=3.0)
        ax.add_patch(Circle((770, 300), 10, facecolor="none", edgecolor="#9a9388", lw=2.2))
        ax.text(770, 282, "VALVE CLOSED", color="#998f82", fontsize=5.5, ha="center", family="monospace")

        # Ratchet / Escapement (280, 300) ticking on each heartbeat
        rpoly = gear_polygon(280, 300, 24, 14, snap.ratchet_angle, tooth_frac=0.22)
        ax.add_patch(Polygon(rpoly, closed=True, facecolor="#9c9487", edgecolor="#111", lw=1.0))
        ax.add_patch(Circle((280, 300), 6, facecolor="#1b1814"))

        # Heart (190, 240) + tightening 4-rib metal ribcage
        hx, hy = 190.0, 240.0
        hscale = 1.0 + 0.14 * snap.heart_envelope
        ax.add_patch(Ellipse((hx, hy), 74 * hscale, 94 * hscale, angle=-8,
                             facecolor="#9e2a2b", edgecolor="#3a0d0e", lw=2.0))
        ax.add_patch(Ellipse((hx - 10, hy - 14), 26 * hscale, 34 * hscale,
                             facecolor="#c94040", alpha=0.55))
        # Metal ribs arching over heart — tighten inward with ribcage_tighten
        squeeze = snap.ribcage_tighten * 11.0
        rib_col = "#ff55aa" if snap.takeover_phase in ("CLAMPING", "METRONOME") else "#8e877c"
        for ry_off in (-28, 0, 28):
            xs = np.linspace(hx - 54 + squeeze, hx + 46 - squeeze, 20)
            ys = hy + ry_off - (18.0 - squeeze * 0.4) * np.sin(np.linspace(0, math.pi, 20))
            ax.plot(xs, ys, color=rib_col, lw=4.5, solid_capstyle="round")
        ax.text(hx - 48, hy - 44, "V1", color="#c8c0b4", fontsize=7, family="monospace", fontweight="bold")

        # Bellows (540, 280) + Out-of-phase inflating lungs (710, 440) & (400, 470)
        b_h = 56 + 22 * snap.lung1_inflate
        ax.add_patch(Rectangle((516, 280 - b_h * 0.5), 48, b_h, facecolor="#4c463e", edgecolor="#111", lw=1.2))
        l1_s = 1.0 + 0.20 * snap.lung1_inflate
        l2_s = 1.0 + 0.20 * snap.lung2_inflate
        ax.add_patch(Ellipse((710, 440), 110 * l1_s, 148 * l1_s, angle=-8,
                             facecolor="#b87d76", edgecolor="#4a2824", lw=2.0, alpha=0.92))
        ax.add_patch(Ellipse((400, 470), 118 * l2_s, 78 * l2_s, angle=6,
                             facecolor="#ad746e", edgecolor="#4a2824", lw=2.0, alpha=0.92))
        ax.text(710, 440, f"L1\n{int(snap.lung1_inflate*100)}%", color="#231210",
                fontsize=7.5, ha="center", va="center", fontweight="bold", family="monospace")
        ax.text(400, 470, f"L2 {int(snap.lung2_inflate*100)}%", color="#231210",
                fontsize=7.5, ha="center", va="center", fontweight="bold", family="monospace")

        # Torn trachea running toward throat
        ax.plot([555, 650, 745], [300, 290, 232], color="#cbb49a", lw=5.5, alpha=0.85)
        ax.plot([795, 835], [200, 175], color="#cbb49a", lw=5.0, alpha=0.8)
        ax.add_patch(Circle((748, 230), 6, facecolor="#7b1d1d"))

        # Exiled straining throat (855, 140)
        tx, ty = 855.0 + (snap.throat_strain * 3.5 * math.sin(snap.sim_time_s * 35.0)), 140.0
        ax.add_patch(Ellipse((tx, ty), 56, 86, angle=8, facecolor="#6f6a66", edgecolor="#2b2623", lw=1.8))
        ax.add_patch(Rectangle((tx - 18, ty - 8), 36, 14, facecolor="#3f3a34", edgecolor="#111", lw=1.2))
        ax.text(tx, ty + 55, "THROAT", color="#8c8378", fontsize=6, ha="center", family="monospace")

        # Plaque ("STOP TALKING")
        ax.add_patch(Rectangle((600, 560), 160, 28, facecolor="#2c2620", edgecolor="#8c7b65", lw=1.4))
        ax.text(680, 574, "STOP TALKING", color="#d8cbb8", fontsize=8.5, ha="center", va="center",
                family="monospace", fontweight="bold")

        # ====================================================================
        # ALL 5 EYES (with personalities, pupils, lids, occluding gear, X-cuts)
        # ====================================================================
        eye_radii = [28, 17, 21, 13, 14]
        eye_labels = ["DOM", "REV4", "X-OUT", "TRAP", "HIDDEN"]
        for i, es in enumerate(snap.eyes):
            ex, ey = es.board_x, es.board_y
            r = eye_radii[i]

            if i == 4:
                # Hidden eye: only drawn when reveal > 0.05
                if es.reveal < 0.05:
                    ax.add_patch(Circle((ex, ey), r, facecolor="none", edgecolor="#555", ls="--", lw=0.9))
                    ax.text(ex, ey + 24, "HIDDEN (retracted)", color="#777", fontsize=6, ha="center", family="monospace")
                    continue
                r_vis = r * es.reveal
                ax.add_patch(Circle((ex, ey), r_vis, facecolor="#e8e2d5", edgecolor="#111", lw=1.2))
                px = ex + (es.pan_deg / 45.0) * r_vis * 0.55
                ax.add_patch(Circle((px, ey), r_vis * 0.42, facecolor="#4c6b50"))
                ax.add_patch(Circle((px, ey), r_vis * 0.22, facecolor="#0a0a0a"))
                ax.text(ex, ey + 24, f"HIDDEN ({int(es.reveal*100)}%)", color="#82e0aa",
                        fontsize=6.5, ha="center", family="monospace", fontweight="bold")
                continue

            # Sclera color per revision
            sclera = ["#f0eae0", "#d4cca8", "#d9cfc5", "#c8bfb2"][i]
            edge_c = "#ff4444" if es.straining else "#181410"
            ax.add_patch(Circle((ex, ey), r, facecolor=sclera, edgecolor=edge_c, lw=2.0 if es.straining else 1.4))

            # Iris & pupil offset by pan/tilt
            px = ex + (es.pan_deg / 45.0) * r * 0.52
            py = ey - (es.tilt_deg / 30.0) * r * 0.42
            iris_col = ["#4a6e7c", "#7e7a5a", "#6e4b45", "#5a554c"][i]
            ax.add_patch(Circle((px, py), r * 0.46, facecolor=iris_col))
            ax.add_patch(Circle((px, py), r * 0.24, facecolor="#0b0908"))
            ax.add_patch(Circle((px - r * 0.12, py - r * 0.12), r * 0.09, facecolor="#ffffff", alpha=0.8))

            # Dominant eye eyelids (blink / squint / startle flare)
            if i == 0:
                close_frac = clamp(1.0 - es.lid_open, 0.0, 1.0)
                if close_frac > 0.02:
                    lid_h = r * close_frac * 1.05
                    ax.add_patch(Rectangle((ex - r - 2, ey - r - 2), 2 * r + 4, lid_h + 2,
                                           facecolor="#4a2e28", edgecolor="#1a0e0c", lw=0.8))
                    ax.add_patch(Rectangle((ex - r - 2, ey + r - lid_h), 2 * r + 4, lid_h + 2,
                                           facecolor="#4a2e28", edgecolor="#1a0e0c", lw=0.8))

            # REV4 wide-toothed 5T occluding gear rotating in front of eye
            if i == 1:
                og = gear_polygon(ex, ey, r * 1.45, 5, snap.gear_angles[1] * 0.85, tooth_frac=0.35)
                ax.add_patch(Polygon(og, closed=True, facecolor="none", edgecolor="#9b9284", lw=2.4, alpha=0.8))

            # Crossed-out eye: X of cuts + rusted staples
            if i == 2:
                ax.plot([ex - r * 0.78, ex + r * 0.78], [ey - r * 0.78, ey + r * 0.78], color="#641515", lw=2.2)
                ax.plot([ex - r * 0.78, ex + r * 0.78], [ey + r * 0.78, ey - r * 0.78], color="#641515", lw=2.2)
                for sx, sy in [(-7, -7), (7, 7), (-7, 7), (7, -7)]:
                    ax.plot([ex + sx - 2, ex + sx + 2], [ey + sy + 2, ey + sy - 2], color="#a05a2c", lw=1.6)

            tag = f"{eye_labels[i]} {es.pan_deg:+.0f}°"
            if es.straining:
                tag += "!"
            ax.text(ex, ey + r + 13, tag, color="#d0c8bc", fontsize=6.5, ha="center", family="monospace")

        ax.set_title("914 × 610 mm D5 Landscape Board (Live Actuators & 5 Eye Personalities)",
                     color="#d5cec2", fontsize=9.5, family="monospace", pad=6)

        # ====================================================================
        # PANEL B: TOP-DOWN ROOM RADAR VIEW + GAZE RAYS
        # ====================================================================
        ar = self.ax_radar
        ar.clear()
        ar.set_facecolor("#121417")
        ar.set_xlim(-2100, 2100)
        ar.set_ylim(-150, 3700)
        ar.invert_yaxis()  # wall at top, room extends downward
        ar.grid(True, color="#252a30", ls=":", lw=0.6)
        ar.tick_params(colors="#8b949e", labelsize=7)
        ar.set_xlabel("Lateral X (mm)", color="#8b949e", fontsize=8)
        ar.set_ylabel("Distance Y from wall (mm)", color="#8b949e", fontsize=8)

        # Radar detection range arc (3.5m)
        ar.add_patch(Wedge((0, 0), 3500, 20, 160, facecolor="#1b2631", edgecolor="#34495e", lw=1.0, alpha=0.45))
        # Board footprint on wall (-457..+457 mm)
        ar.plot([-457, 457], [0, 0], color="#c89d70", lw=6.0, solid_capstyle="butt")

        # Draw gaze rays from each active eye into the room
        ray_colors = ["#5dade2", "#f4d03f", "#e74c3c", "#af7ac5", "#58d68d"]
        for i, es in enumerate(snap.eyes):
            if i == 4 and es.reveal < 0.2:
                continue
            ex_room = es.board_x - 457.0
            rad = math.radians(es.pan_deg)
            ray_len = 2600.0 if i != 4 else 1100.0
            ar.plot([ex_room, ex_room + ray_len * math.sin(rad)],
                    [0, ray_len * math.cos(rad)],
                    color=ray_colors[i], lw=1.4 if i == 0 else 1.0, alpha=0.72,
                    ls="--" if i == 2 else "-")

        # Draw simulated people
        for idx, p in enumerate(snap.people):
            is_pri = idx == snap.primary_idx
            is_sec = idx == snap.secondary_idx
            pcol = "#ff4d4d" if is_pri else ("#f39c12" if is_sec else "#7f8c8d")
            ar.scatter([p.x_mm], [p.y_mm], s=140 if is_pri else 100, color=pcol, edgecolor="#ffffff", zorder=6)
            role = "PRI" if is_pri else ("SEC" if is_sec else "IGN")
            ar.text(p.x_mm + 90, p.y_mm, f"{p.label} ({role})\n{p.dist_mm/1000:.2f}m",
                    color="#eef2f5", fontsize=7.5, family="monospace")

        ar.set_title("mmWave Radar Top-Down Room View & Eye Gaze Rays",
                     color="#d5cec2", fontsize=9.5, family="monospace", pad=6)

        # ====================================================================
        # PANEL C: LIVE TELEMETRY (Fear Cascade + HRV BPM + Out-of-Phase Lungs)
        # ====================================================================
        at = self.ax_tele
        at.clear()
        at.set_facecolor("#141518")
        at.grid(True, color="#252830", ls=":", lw=0.6)
        at.tick_params(colors="#8b949e", labelsize=7.5)

        if len(self.hist_t) > 2:
            t_arr = np.array(self.hist_t)
            at.plot(t_arr, self.hist_th, color="#e74c3c", lw=1.8, label="Cascade: Heart (0.0s)")
            at.plot(t_arr, self.hist_tr, color="#f39c12", lw=1.3, label="Cascade: Ratchet (+0.45s)")
            at.plot(t_arr, self.hist_tg, color="#f1c40f", lw=1.2, ls="--", label="Cascade: Gears (+0.90s)")
            at.plot(t_arr, self.hist_tl, color="#5dade2", lw=1.6, label="Cascade: Lungs (+1.35s)")
            at.plot(t_arr, [v * 0.5 for v in self.hist_l1], color="#d98880", lw=1.1, alpha=0.85, label="Lung 1 (×0.5)")
            at.plot(t_arr, [v * 0.5 for v in self.hist_l2], color="#a9cce3", lw=1.1, alpha=0.75, ls=":", label="Lung 2 (×0.5)")
            # Normalize BPM onto 0..1 band for clean single-axis view (40..150 bpm -> 0..1)
            bpm_norm = [(b - 40.0) / 110.0 for b in self.hist_bpm]
            at.plot(t_arr, bpm_norm, color="#ff55aa", lw=1.3, alpha=0.9, label="Heart BPM (40–150 norm)")
            at.set_xlim(max(0.0, t_arr[-1] - 18.0), max(18.0, t_arr[-1] + 0.5))

        at.set_ylim(-0.05, 1.12)
        at.set_xlabel("Time (s)", color="#8b949e", fontsize=8)
        at.set_ylabel("Normalized Level (0..1)", color="#8b949e", fontsize=8)
        if len(self.hist_t) > 2:
            at.legend(loc="upper left", ncol=4, fontsize=7.2, facecolor="#1a1c20", edgecolor="#333", labelcolor="#d5cec2")
        at.set_title("Live Telemetry — Fear Cascade Delays, Chaotic HRV vs Metronome, & Out-of-Phase Lungs",
                     color="#d5cec2", fontsize=9.5, family="monospace", pad=5)


def run_headless_demo(cfg_path: Optional[Path], out_dir: Path) -> None:
    matplotlib.use("Agg")
    from PIL import Image

    out_dir.mkdir(parents=True, exist_ok=True)
    engine = HostBehaviourEngine(load_config(cfg_path), seed=108)
    # Speed up hidden-eye alone delay slightly for concise demo video (still realistic!)
    engine.cfg["eye_personalities"]["hidden_alone_delay_s"] = 5.0
    renderer = BoardRenderer(engine, interactive=False)

    dt = 0.05  # 20 Hz simulation for fast crisp demo export
    total_s = 38.0
    steps = int(total_s / dt)

    keyframes = {
        7.5:  "01_idle_hidden_peek.png",
        10.7: "02_startle_freeze.png",
        17.5: "03_tense_multiperson.png",
        24.5: "04_takeover_metronome.png",
        33.5: "05_recover_settling.png",
    }
    saved_kf = set()
    gif_frames: List[Image.Image] = []

    for i in range(steps):
        t = i * dt
        # Choreographed 38-second multi-state validation scenario
        if t < 10.0:
            people: List[SimPerson] = []
        elif t < 15.0:
            # Person 1 walks in from right toward center
            px = 950.0 - (t - 10.0) * 140.0
            py = 1450.0 - (t - 10.0) * 110.0
            people = [SimPerson(px, py, 28.0 if t < 13.5 else 6.0, "P1")]
        elif t < 29.0:
            # Person 2 enters on the left -> Multi-person split attention!
            p1 = SimPerson(380.0 + 180.0 * math.sin((t - 15.0) * 0.6), 920.0, 14.0, "P1")
            p2 = SimPerson(-780.0, 1650.0, 8.0, "P2")
            people = [p1, p2]
            if 20.0 <= t < 20.06:
                engine.trigger_takeover()
        else:
            # Both leave -> RECOVER -> IDLE
            people = []

        snap = engine.step(dt, people)
        renderer.record_history(snap)

        # Save keyframe PNGs
        for kt, fname in keyframes.items():
            if fname not in saved_kf and t >= kt:
                renderer.draw(snap)
                renderer.fig.savefig(out_dir / fname, dpi=125, facecolor=renderer.fig.get_facecolor())
                saved_kf.add(fname)

        # Capture every 4th step (5 fps) for compact animated GIF
        if i % 4 == 0:
            renderer.draw(snap)
            renderer.fig.canvas.draw()
            buf = np.asarray(renderer.fig.canvas.buffer_rgba())[..., :3]
            img = Image.fromarray(buf).resize((960, 570), Image.Resampling.LANCZOS)
            gif_frames.append(img)

    gif_path = out_dir / "human_on_display_sim.gif"
    gif_frames[0].save(
        gif_path,
        save_all=True,
        append_images=gif_frames[1:],
        duration=160,
        loop=0,
        optimize=True,
    )
    print(f"Saved {len(saved_kf)} keyframes and {len(gif_frames)}-frame GIF to {out_dir}")


def run_interactive(cfg_path: Optional[Path]) -> None:
    from matplotlib.animation import FuncAnimation

    engine = HostBehaviourEngine(load_config(cfg_path), seed=42)
    renderer = BoardRenderer(engine, interactive=True)

    def update(_frame):
        if not renderer.paused:
            snap = engine.step(0.05, renderer.people)
            # Decay synthetic sudden-move speed
            for p in renderer.people:
                p.speed_cms *= 0.80
            renderer.record_history(snap)
            renderer.draw(snap)

    _anim = FuncAnimation(renderer.fig, update, interval=50, cache_frame_data=False)
    print("Controls: Move mouse in Radar panel = P1 | Click = toggle P2 | T = Takeover | C = Clear | S = Spike | Space = Pause")
    renderer.plt.show()


def main() -> None:
    ap = argparse.ArgumentParser(description="Human on Display — W10 2D Behaviour Simulator")
    ap.add_argument("--config", type=Path, default=None, help="Path to JSON config file")
    ap.add_argument("--demo-out", type=Path, default=None, help="Run headless 38s demo and export PNGs + GIF")
    args = ap.parse_args()

    if args.demo_out is not None:
        run_headless_demo(args.config, args.demo_out)
    else:
        run_interactive(args.config)


if __name__ == "__main__":
    main()
