"""Programmatic high-contrast Tkinter Canvas diagrams for core study concepts."""

import tkinter as tk
from typing import Callable, Dict, Iterable, Optional

from src.ui.theme import Theme


DIAGRAM_TITLES: Dict[str, str] = {
    "pwm": "PWM Duty Cycle (25% / 50% / 75%)",
    "quadrature_encoder": "Quadrature Encoder (Channels A & B)",
    "gray_code": "Binary 0111->1000 Glitch vs. Gray Code",
    "i2c_vs_spi": "I2C (2-Wire Bus) vs. SPI (Chip Select)",
    "h_bridge": "H-Bridge Current Reversal & Flyback Diodes",
    "p_vs_pd": "P-Only Oscillation vs. PD Damped Response",
    "potential_fields": "Potential Fields (Attract / Repel / Uniform)",
    "c_space": "C-Space Obstacle Inflation (Radius r)",
    "grid_vs_quadtree": "Regular Grid vs. Adaptive Quadtree",
    "inverse_square": "Inverse Square Signal Drop vs. Mesh Hops",
}


def match_diagram_id(tags: Iterable[str], prompt: str = "") -> Optional[str]:
    """Return a matching diagram key based on question tags or prompt text."""
    text = (" ".join(tags) + " " + prompt).lower()
    checks = [
        ("pwm", ["pwm", "duty cycle"]),
        ("quadrature_encoder", ["quadrature"]),
        ("gray_code", ["gray code", "0111", "1000", "4-bit"]),
        ("i2c_vs_spi", ["i2c", "spi", "buses"]),
        ("h_bridge", ["h-bridge", "flyback", "shoot-through", "inductive"]),
        ("p_vs_pd", ["wall-follower", "overshoot", "p-only", "pd controller", "damping", "pid"]),
        ("potential_fields", ["potential field", "repulsion", "attraction", "tangential"]),
        ("c_space", ["c-space", "configuration space", "obstacle inflation"]),
        ("grid_vs_quadtree", ["quadtree", "occupancy grid", "regular grid"]),
        ("inverse_square", ["mesh", "transmit power", "inverse square", "lora"]),
    ]
    for key, keywords in checks:
        if any(kw in text for kw in keywords):
            return key
    return None


class DiagramRenderer(tk.Frame):
    """Renders clean, offline visual diagrams onto a Tkinter Canvas."""

    def __init__(self, parent: tk.Widget, width: int = 480, height: int = 230) -> None:
        super().__init__(
            parent,
            bg=Theme.BG_INPUT,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
        )
        self.canvas_w = width
        self.canvas_h = height

        self.title_label = tk.Label(
            self,
            text="",
            bg=Theme.BG_INPUT,
            fg=Theme.ACCENT_HOVER,
            font=Theme.font(10, bold=True),
            anchor="w",
            padx=10,
            pady=4,
        )
        self.title_label.pack(fill=tk.X)

        self.canvas = tk.Canvas(
            self,
            width=width,
            height=height,
            bg=Theme.BG_INPUT,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=6, pady=(0, 6))

    def render(self, diagram_id: str) -> bool:
        """Draw the specified diagram. Returns True if found and drawn."""
        drawers: Dict[str, Callable[[], None]] = {
            "pwm": self._draw_pwm,
            "quadrature_encoder": self._draw_quadrature,
            "gray_code": self._draw_gray_code,
            "i2c_vs_spi": self._draw_i2c_vs_spi,
            "h_bridge": self._draw_h_bridge,
            "p_vs_pd": self._draw_p_vs_pd,
            "potential_fields": self._draw_potential_fields,
            "c_space": self._draw_c_space,
            "grid_vs_quadtree": self._draw_grid_vs_quadtree,
            "inverse_square": self._draw_inverse_square,
        }
        drawer = drawers.get(diagram_id)
        if drawer is None:
            return False
        self.canvas.delete("all")
        self.title_label.config(text=DIAGRAM_TITLES.get(diagram_id, diagram_id))
        drawer()
        return True

    def _draw_pwm(self) -> None:
        c = self.canvas
        rows = [("25% Duty", 0.25, 38), ("50% Duty", 0.50, 102), ("75% Duty", 0.75, 166)]
        x0, x_end = 90, 450
        period = 90
        amp = 32
        for label, duty, base_y in rows:
            c.create_text(14, base_y - 14, text=label, fill=Theme.TEXT_PRIMARY, anchor="w", font=Theme.font(9, bold=True))
            c.create_line(x0, base_y, x_end, base_y, fill=Theme.BORDER, dash=(2, 2))
            pts = []
            x = x0
            while x < x_end:
                on_w = int(period * duty)
                pts.extend([x, base_y, x, base_y - amp, x + on_w, base_y - amp, x + on_w, base_y, x + period, base_y])
                x += period
            c.create_line(*pts, fill=Theme.SUCCESS, width=2)
        c.create_text(270, 205, text="Full voltage during ON slices preserves torque; duty cycle sets average speed.", fill=Theme.TEXT_SECONDARY, font=Theme.font(8))

    def _draw_quadrature(self) -> None:
        c = self.canvas
        x0, period = 75, 100
        # Channel A
        c.create_text(14, 58, text="Ch A", fill=Theme.ACCENT_HOVER, anchor="w", font=Theme.font(10, bold=True))
        pts_a = []
        for k in range(4):
            xs = x0 + k * period
            pts_a.extend([xs, 78, xs, 40, xs + 50, 40, xs + 50, 78, xs + 100, 78])
        c.create_line(*pts_a, fill=Theme.ACCENT_HOVER, width=2)
        # Channel B (shifted 25 px = 90 deg)
        c.create_text(14, 128, text="Ch B", fill=Theme.WARNING, anchor="w", font=Theme.font(10, bold=True))
        pts_b = [x0, 148]
        for k in range(4):
            xs = x0 + k * period + 25
            pts_b.extend([xs, 148, xs, 110, xs + 50, 110, xs + 50, 148, xs + 75, 148])
        c.create_line(*pts_b, fill=Theme.WARNING, width=2)
        c.create_line(x0, 32, x0, 160, fill=Theme.TEXT_MUTED, dash=(3, 3))
        c.create_line(x0 + 25, 32, x0 + 25, 160, fill=Theme.TEXT_MUTED, dash=(3, 3))
        c.create_text(115, 22, text="90 deg offset", fill=Theme.TEXT_PRIMARY, font=Theme.font(8, bold=True))
        c.create_text(240, 185, text="A leads B -> Clockwise   |   B leads A -> Counter-Clockwise", fill=Theme.TEXT_SECONDARY, font=Theme.font(9))

    def _draw_gray_code(self) -> None:
        c = self.canvas
        # Left box: Standard Binary
        c.create_rectangle(18, 22, 228, 195, outline=Theme.DANGER, fill=Theme.BG_CARD)
        c.create_text(123, 38, text="Standard Binary (Risky)", fill=Theme.DANGER, font=Theme.font(9, bold=True))
        c.create_text(123, 72, text="Sector 7:  0 1 1 1", fill=Theme.TEXT_PRIMARY, font=Theme.mono_font(10))
        c.create_text(123, 98, text="Sector 8:  1 0 0 0", fill=Theme.TEXT_PRIMARY, font=Theme.mono_font(10))
        c.create_text(123, 126, text="4 bits flip at once!", fill=Theme.WARNING, font=Theme.font(9, bold=True))
        c.create_text(123, 158, text="Skew reads 0000 or 1111\n-> violent arm jerk", fill=Theme.TEXT_SECONDARY, font=Theme.font(8), justify=tk.CENTER)

        # Right box: Gray Code
        c.create_rectangle(250, 22, 462, 195, outline=Theme.SUCCESS, fill=Theme.BG_CARD)
        c.create_text(356, 38, text="Gray Code (Safe)", fill=Theme.SUCCESS, font=Theme.font(9, bold=True))
        c.create_text(356, 72, text="Sector 7:  0 1 0 0", fill=Theme.TEXT_PRIMARY, font=Theme.mono_font(10))
        c.create_text(356, 98, text="Sector 8:  1 1 0 0", fill=Theme.TEXT_PRIMARY, font=Theme.mono_font(10))
        c.create_text(356, 126, text="Only 1 bit flips!", fill=Theme.SUCCESS, font=Theme.font(9, bold=True))
        c.create_text(356, 158, text="Skew can only read 7 or 8\n-> smooth motion", fill=Theme.TEXT_SECONDARY, font=Theme.font(8), justify=tk.CENTER)

    def _draw_i2c_vs_spi(self) -> None:
        c = self.canvas
        # I2C
        c.create_rectangle(16, 18, 226, 200, outline=Theme.BORDER, fill=Theme.BG_CARD)
        c.create_text(121, 34, text="I2C Bus (2 Shared Wires)", fill=Theme.ACCENT_HOVER, font=Theme.font(9, bold=True))
        c.create_rectangle(30, 56, 86, 160, outline=Theme.ACCENT, fill=Theme.BG_ELEVATED)
        c.create_text(58, 108, text="MCU", fill=Theme.TEXT_PRIMARY, font=Theme.font(9, bold=True))
        c.create_line(86, 82, 212, 82, fill=Theme.SUCCESS, width=2)
        c.create_line(86, 128, 212, 128, fill=Theme.WARNING, width=2)
        c.create_text(112, 72, text="SDA", fill=Theme.SUCCESS, font=Theme.font(8, bold=True))
        c.create_text(112, 118, text="SCL", fill=Theme.WARNING, font=Theme.font(8, bold=True))
        for idx, (x, addr) in enumerate([(136, "0x29"), (178, "0x68")]):
            c.create_rectangle(x, 148, x + 36, 180, outline=Theme.BORDER, fill=Theme.BG_ELEVATED)
            c.create_text(x + 18, 164, text=addr, fill=Theme.TEXT_PRIMARY, font=Theme.font(8))
            c.create_line(x + 10, 82, x + 10, 148, fill=Theme.SUCCESS)
            c.create_line(x + 26, 128, x + 26, 148, fill=Theme.WARNING)

        # SPI
        c.create_rectangle(244, 18, 464, 200, outline=Theme.BORDER, fill=Theme.BG_CARD)
        c.create_text(354, 34, text="SPI Bus (Fast + CS Pins)", fill=Theme.WARNING, font=Theme.font(9, bold=True))
        c.create_rectangle(256, 56, 312, 170, outline=Theme.WARNING, fill=Theme.BG_ELEVATED)
        c.create_text(284, 112, text="MCU", fill=Theme.TEXT_PRIMARY, font=Theme.font(9, bold=True))
        c.create_line(312, 72, 448, 72, fill=Theme.ACCENT_HOVER, width=2)
        c.create_line(312, 92, 448, 92, fill=Theme.SUCCESS, width=2)
        c.create_line(312, 112, 448, 112, fill=Theme.TEXT_SECONDARY, width=2)
        c.create_line(312, 136, 370, 136, fill=Theme.DANGER, width=2)
        c.create_line(312, 156, 418, 156, fill=Theme.DANGER, width=2)
        c.create_text(335, 63, text="SCK/DATA", fill=Theme.ACCENT_HOVER, font=Theme.font(7))
        c.create_text(334, 146, text="CS1 / CS2", fill=Theme.DANGER, font=Theme.font(7))
        for x, lbl in [(360, "Dev1"), (408, "Dev2")]:
            c.create_rectangle(x, 125, x + 38, 178, outline=Theme.BORDER, fill=Theme.BG_ELEVATED)
            c.create_text(x + 19, 152, text=lbl, fill=Theme.TEXT_PRIMARY, font=Theme.font(8))

    def _draw_h_bridge(self) -> None:
        c = self.canvas
        c.create_line(140, 30, 340, 30, fill=Theme.DANGER, width=2)
        c.create_text(240, 18, text="+V Motor Supply", fill=Theme.DANGER, font=Theme.font(8, bold=True))
        c.create_line(140, 175, 340, 175, fill=Theme.TEXT_MUTED, width=2)
        c.create_text(240, 188, text="Ground (GND)", fill=Theme.TEXT_MUTED, font=Theme.font(8, bold=True))

        # Left and right legs
        c.create_line(170, 30, 170, 175, fill=Theme.TEXT_SECONDARY, width=2)
        c.create_line(310, 30, 310, 175, fill=Theme.TEXT_SECONDARY, width=2)
        # Switches
        for x, y, lbl, col in [
            (170, 62, "S1 (ON)", Theme.SUCCESS),
            (310, 62, "S2 (OFF)", Theme.TEXT_MUTED),
            (170, 142, "S3 (OFF)", Theme.TEXT_MUTED),
            (310, 142, "S4 (ON)", Theme.SUCCESS),
        ]:
            c.create_rectangle(x - 28, y - 12, x + 28, y + 12, fill=Theme.BG_CARD, outline=col, width=2)
            c.create_text(x, y, text=lbl, fill=col, font=Theme.font(8, bold=True))

        # Motor + Flyback diodes
        c.create_line(170, 102, 310, 102, fill=Theme.ACCENT_HOVER, width=3)
        c.create_oval(218, 82, 262, 122, fill=Theme.BG_ELEVATED, outline=Theme.ACCENT_HOVER, width=2)
        c.create_text(240, 102, text="M", fill=Theme.TEXT_PRIMARY, font=Theme.font(11, bold=True))
        c.create_text(240, 60, text="S1+S4 -> Forward  |  S2+S3 -> Reverse", fill=Theme.TEXT_SECONDARY, font=Theme.font(8))
        c.create_text(240, 208, text="Flyback diodes across switches safely loop inductive turn-off spikes.", fill=Theme.WARNING, font=Theme.font(8))

    def _draw_p_vs_pd(self) -> None:
        c = self.canvas
        # Target line
        c.create_line(50, 105, 450, 105, fill=Theme.TEXT_MUTED, dash=(4, 3))
        c.create_text(448, 94, text="Target", fill=Theme.TEXT_MUTED, anchor="e", font=Theme.font(8))
        # P-only divergent wave
        p_pts = [50, 145, 95, 65, 145, 155, 200, 48, 255, 170, 315, 32, 375, 184]
        c.create_line(*p_pts, smooth=True, fill=Theme.DANGER, width=2)
        c.create_text(135, 30, text="P-Only (High Kp): swings wider & crashes", fill=Theme.DANGER, font=Theme.font(8, bold=True))
        # PD damped wave
        pd_pts = [50, 145, 105, 82, 165, 114, 225, 101, 285, 106, 360, 105, 440, 105]
        c.create_line(*pd_pts, smooth=True, fill=Theme.SUCCESS, width=3)
        c.create_text(335, 134, text="PD Control: D damps momentum & settles", fill=Theme.SUCCESS, font=Theme.font(8, bold=True))

    def _draw_potential_fields(self) -> None:
        c = self.canvas
        boxes = [
            (18, "Attraction (Goal)", Theme.SUCCESS),
            (168, "Repulsion (Obstacle)", Theme.DANGER),
            (318, "Uniform (Corridor)", Theme.ACCENT_HOVER),
        ]
        for bx, title, col in boxes:
            c.create_rectangle(bx, 22, bx + 138, 195, outline=Theme.BORDER, fill=Theme.BG_CARD)
            c.create_text(bx + 69, 38, text=title, fill=col, font=Theme.font(8, bold=True))

        # Attraction arrows inward
        gx, gy = 87, 116
        c.create_oval(gx - 10, gy - 10, gx + 10, gy + 10, fill=Theme.SUCCESS, outline="")
        for dx, dy in [(-36, -36), (36, -36), (-36, 36), (36, 36), (0, -44), (0, 44)]:
            c.create_line(gx + dx, gy + dy, gx + dx * 0.35, gy + dy * 0.35, arrow=tk.LAST, fill=Theme.SUCCESS, width=2)

        # Repulsion arrows outward
        ox, oy = 237, 116
        c.create_oval(ox - 10, oy - 10, ox + 10, oy + 10, fill=Theme.DANGER, outline="")
        for dx, dy in [(-36, -36), (36, -36), (-36, 36), (36, 36), (0, -44), (0, 44)]:
            c.create_line(ox + dx * 0.35, oy + dy * 0.35, ox + dx, oy + dy, arrow=tk.LAST, fill=Theme.DANGER, width=2)

        # Uniform arrows parallel
        for row_y in [78, 116, 154]:
            c.create_line(342, row_y, 430, row_y, arrow=tk.LAST, fill=Theme.ACCENT_HOVER, width=2)

    def _draw_c_space(self) -> None:
        c = self.canvas
        # Left: Physical space
        c.create_rectangle(18, 22, 228, 198, outline=Theme.BORDER, fill=Theme.BG_CARD)
        c.create_text(123, 38, text="Real World (Radius r)", fill=Theme.TEXT_PRIMARY, font=Theme.font(9, bold=True))
        c.create_rectangle(125, 65, 205, 165, fill=Theme.TEXT_MUTED, outline="")
        c.create_text(165, 115, text="Wall", fill=Theme.BG_DARK, font=Theme.font(9, bold=True))
        c.create_oval(45, 95, 95, 145, fill=Theme.ACCENT, outline=Theme.TEXT_PRIMARY, width=2)
        c.create_text(70, 120, text="r", fill=Theme.TEXT_PRIMARY, font=Theme.font(9, bold=True))

        # Right: C-Space
        c.create_rectangle(250, 22, 462, 198, outline=Theme.SUCCESS, fill=Theme.BG_CARD)
        c.create_text(356, 38, text="C-Space (Inflated by r)", fill=Theme.SUCCESS, font=Theme.font(9, bold=True))
        c.create_rectangle(338, 48, 448, 182, fill=Theme.WARNING_BG, outline=Theme.WARNING, dash=(3, 2))
        c.create_rectangle(357, 65, 437, 165, fill=Theme.TEXT_MUTED, outline="")
        c.create_text(397, 115, text="Wall+r", fill=Theme.BG_DARK, font=Theme.font(8, bold=True))
        c.create_oval(286, 115, 296, 125, fill=Theme.SUCCESS, outline="")
        c.create_text(291, 140, text="Point", fill=Theme.SUCCESS, font=Theme.font(8, bold=True))

    def _draw_grid_vs_quadtree(self) -> None:
        c = self.canvas
        # Left: Regular Grid
        c.create_text(123, 22, text="Regular Grid (Uniform)", fill=Theme.WARNING, font=Theme.font(9, bold=True))
        x0, y0, size, step = 43, 38, 160, 20
        c.create_rectangle(x0, y0, x0 + size, y0 + size, fill=Theme.BG_CARD, outline=Theme.BORDER)
        for d in range(step, size, step):
            c.create_line(x0 + d, y0, x0 + d, y0 + size, fill=Theme.BORDER)
            c.create_line(x0, y0 + d, x0 + size, y0 + d, fill=Theme.BORDER)
        c.create_rectangle(x0 + 80, y0 + 80, x0 + 140, y0 + 140, fill=Theme.DANGER, outline="")

        # Right: Quadtree
        c.create_text(356, 22, text="Quadtree (Adaptive)", fill=Theme.SUCCESS, font=Theme.font(9, bold=True))
        qx, qy = 276, 38
        c.create_rectangle(qx, qy, qx + size, qy + size, fill=Theme.BG_CARD, outline=Theme.SUCCESS)
        c.create_line(qx + 80, qy, qx + 80, qy + size, fill=Theme.SUCCESS)
        c.create_line(qx, qy + 80, qx + size, qy + 80, fill=Theme.SUCCESS)
        # Subdivide only bottom-right quadrant near obstacle
        c.create_line(qx + 120, qy + 80, qx + 120, qy + 160, fill=Theme.SUCCESS)
        c.create_line(qx + 80, qy + 120, qx + 160, qy + 120, fill=Theme.SUCCESS)
        c.create_rectangle(qx + 80, qy + 80, qx + 140, qy + 140, fill=Theme.DANGER, outline="")

    def _draw_inverse_square(self) -> None:
        c = self.canvas
        sx, sy = 44, 110
        c.create_oval(sx - 8, sy - 8, sx + 8, sy + 8, fill=Theme.ACCENT, outline="")
        c.create_line(sx, sy, 430, 35, fill=Theme.TEXT_MUTED, dash=(3, 2))
        c.create_line(sx, sy, 430, 185, fill=Theme.TEXT_MUTED, dash=(3, 2))
        for dist_x, lbl, col in [
            (150, "1x -> Full", Theme.SUCCESS),
            (270, "2x -> 1/4", Theme.WARNING),
            (390, "3x -> 1/9", Theme.DANGER),
        ]:
            c.create_line(dist_x, 55, dist_x, 165, fill=col, width=2)
            c.create_text(dist_x, 182, text=lbl, fill=col, font=Theme.font(8, bold=True))
        c.create_text(245, 206, text="Short mesh hops keep power low instead of shouting over walls.", fill=Theme.TEXT_SECONDARY, font=Theme.font(8))
