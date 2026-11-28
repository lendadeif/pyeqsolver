"""Matplotlib visualization of Gaussian elimination steps.

matplotlib is optional: it is imported lazily so the core solver keeps
working without it.
"""

from __future__ import annotations

import math
import os
from fractions import Fraction

from .steps import Step, format_number

# ------------------------------------------------------------------ palette
INK = "#1f2937"            # main text
MUTED = "#6b7280"          # column labels
BRACKET = "#374151"        # matrix brackets
DIVIDER = "#9ca3af"        # dashed line before the right-hand side
PAGE_BG = "#eef1f6"        # figure background
CARD_BG = "#ffffff"        # panel card
CARD_EDGE = "#e2e6ee"
CARD_SHADOW = "#d9dee8"
ARROW = "#a3acba"

PIVOT_COLOR = "#fbbf24"      # amber - the pivot cell
PIVOT_ROW_COLOR = "#bfdbfe"  # blue  - row used to eliminate
TARGET_COLOR = "#fecaca"     # red   - row being modified
SWAP_COLOR = "#bbf7d0"       # green - rows that were swapped
RESULT_COLOR = "#dcfce7"     # green - final result box

# Header highlighter colors (one per kind of step)
HEADER_COLORS = {
    "initial": "#dbeafe",     # blue
    "swap": "#bbf7d0",        # green
    "normalize": "#fef08a",   # yellow
    "eliminate": "#fecaca",   # red
    "triangular": "#e9d5ff",  # purple
    "result": "#86efac",      # strong green
}


def _require_matplotlib():
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:  # pragma: no cover
        raise ImportError(
            "Visualization needs matplotlib. Install it with: pip install matplotlib"
        ) from exc
    return plt


def _chip(ax, x, y, w, h, color, zorder=0, radius=0.14, edge="none"):
    """Rounded rectangle in data coordinates."""
    from matplotlib.patches import FancyBboxPatch
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle=f"round,pad=0,rounding_size={radius}",
        facecolor=color, edgecolor=edge, linewidth=1.2, zorder=zorder))


class GaussianVisualizer:
    def __init__(
        self,
        steps: list[Step],
        variables: list[str] | None = None,
        solution: dict | None = None,   # the dict returned by solver.solve()
        precision: int = 4,             # decimals shown for float values
        title: str = "Gaussian Elimination  -  step by step",
    ):
        if not steps:
            raise ValueError("No steps to visualize.")
        self.steps = steps
        self.solution = solution
        self.precision = precision
        self.title = title
        n_cols = len(steps[0].matrix[0]) - 1
        self.variables = variables or [f"x{i + 1}" for i in range(n_cols)]

    # ------------------------------------------------------------------ drawing
    def draw_step(self, ax, step: Step, title_prefix: str = "") -> None:
        """Draw one augmented matrix with highlighted pivot and rows."""
        matrix = step.matrix
        n_rows, n_cols = len(matrix), len(matrix[0])
        self._setup_axes(ax, n_rows, n_cols)

        # Column labels
        for j, name in enumerate(self.variables + ["b"]):
            ax.text(j, -0.8, name, ha="center", va="center", fontsize=10,
                    color=MUTED, style="italic")

        for i, row in enumerate(matrix):
            color = None
            if step.swapped_rows and i in step.swapped_rows:
                color = SWAP_COLOR
            if step.pivot and i == step.pivot[0] and step.target_row is not None:
                color = PIVOT_ROW_COLOR
            if step.target_row is not None and i == step.target_row:
                color = TARGET_COLOR
            if color:
                _chip(ax, -0.47, i - 0.44, n_cols - 0.06, 0.88, color, zorder=0)

            for j, value in enumerate(row):
                is_pivot = step.pivot == (i, j)
                if is_pivot:
                    _chip(ax, j - 0.43, i - 0.4, 0.86, 0.8, PIVOT_COLOR, zorder=1)
                ax.text(
                    j, i, format_number(value, self.precision),
                    ha="center", va="center", fontsize=12, color=INK, zorder=2,
                    fontweight="bold" if is_pivot else "normal",
                )

        # Matrix brackets and the dashed divider before the right-hand side.
        top, bottom = -0.52, n_rows - 0.48
        self._bracket(ax, -0.64, top, bottom, +1)
        self._bracket(ax, n_cols - 0.36, top, bottom, -1)
        ax.plot([n_cols - 1.5, n_cols - 1.5], [top + 0.08, bottom - 0.08],
                color=DIVIDER, linewidth=1.4, linestyle=(0, (3, 3)), zorder=3)

        self._set_header(ax, f"{title_prefix}{step.description}", self._step_kind(step))

    def draw_solution(self, ax, title_prefix: str = "") -> None:
        """Draw the final result as a rounded green box with the same size and
        position as the matrix panels, so it lines up with them in the grid."""
        items = list(self.solution.items())
        n_rows = len(self.steps[0].matrix)
        n_cols = len(self.steps[0].matrix[0])
        self._setup_axes(ax, n_rows, n_cols)

        _chip(ax, -0.5, -0.5, n_cols, n_rows, RESULT_COLOR, zorder=0, radius=0.2,
              edge="#86efac")

        # Spread the variables evenly over the box height.
        slot = n_rows / len(items)
        for i, (name, value) in enumerate(items):
            text = f"{name}  =  {format_number(value, self.precision)}"
            # Exact fractions also get a decimal hint, e.g. "x = 11/5  (= 2.2)".
            if isinstance(value, Fraction) and value.denominator != 1:
                text += f"    (= {format_number(float(value), self.precision)})"
            ax.text((n_cols - 1) / 2, -0.5 + (i + 0.5) * slot, text,
                    ha="center", va="center", fontsize=14, fontweight="bold",
                    color="#14532d", zorder=2)
        self._set_header(ax, f"{title_prefix}Final result", "result")

    # ----------------------------------------------------------------- outputs
    def show_all(self, columns: int = 3, center_last_row: bool = True) -> None:
        """One figure with a panel per step, plus the solution panel."""
        plt = _require_matplotlib()
        self._build_figure(plt, columns, center_last_row)
        plt.show()

    def save_all(self, path: str, columns: int = 3, dpi: int = 150,
                 center_last_row: bool = True) -> str:
        """Save all steps (and the solution) as a single image."""
        plt = _require_matplotlib()
        fig = self._build_figure(plt, columns, center_last_row)
        fig.savefig(path, dpi=dpi)
        plt.close(fig)
        return path

    def save_frames(self, folder: str) -> list[str]:
        """Write step_01.png, step_02.png, ... (and solution.png) into folder."""
        plt = _require_matplotlib()
        os.makedirs(folder, exist_ok=True)
        paths = []
        for index in range(self._panel_count()):
            fig, ax = plt.subplots(figsize=(5.2, 4.2))
            fig.patch.set_facecolor(CARD_BG)
            self._draw_panel(ax, index)
            fig.tight_layout()
            name = f"step_{index + 1:02d}.png" if index < len(self.steps) else "solution.png"
            path = os.path.join(folder, name)
            fig.savefig(path, dpi=150)
            plt.close(fig)
            paths.append(path)
        return paths

    def show_slider(self) -> None:
        """Interactive window: drag a slider to move through the steps."""
        plt = _require_matplotlib()
        from matplotlib.widgets import Slider

        total = self._panel_count()
        fig, ax = plt.subplots(figsize=(6, 5))
        fig.subplots_adjust(bottom=0.2)
        slider_ax = fig.add_axes([0.2, 0.06, 0.6, 0.04])
        slider = Slider(slider_ax, "Step", 1, total, valinit=1, valstep=1)

        def update(_):
            self._draw_panel(ax, int(slider.val) - 1)
            fig.canvas.draw_idle()

        slider.on_changed(update)
        update(None)
        plt.show()

    # ----------------------------------------------------------------- helpers
    @staticmethod
    def _step_kind(step: Step) -> str:
        """Pick the header color from what the step did."""
        if step.swapped_rows:
            return "swap"
        if step.target_row is not None:
            # Normalization modifies the pivot row itself; elimination modifies another row.
            if step.pivot and step.pivot[0] == step.target_row:
                return "normalize"
            return "eliminate"
        if step.description.startswith("Triangular"):
            return "triangular"
        return "initial"

    @staticmethod
    def _set_header(ax, text: str, kind: str) -> None:
        """Title with a highlighter-style colored background."""
        ax.set_title(
            text, fontsize=10.5, fontweight="bold", color=INK, pad=16,
            bbox=dict(boxstyle="round,pad=0.45,rounding_size=0.7",
                      facecolor=HEADER_COLORS[kind], edgecolor="none"),
        )

    @staticmethod
    def _bracket(ax, x, y0, y1, side: int) -> None:
        """Square bracket; side=+1 opens to the right, -1 opens to the left."""
        tick = 0.14
        ax.plot([x + side * tick, x, x, x + side * tick], [y0, y0, y1, y1],
                color=BRACKET, linewidth=1.8, solid_capstyle="round",
                solid_joinstyle="round", zorder=3)

    @staticmethod
    def _setup_axes(ax, n_rows: int, n_cols: int) -> None:
        """Same limits for every panel, so all grids share size and position."""
        ax.clear()
        ax.set_xlim(-0.85, n_cols - 0.15)
        ax.set_ylim(n_rows - 0.4, -1.15)  # inverted: row 0 at the top
        ax.set_aspect("equal")
        ax.axis("off")

    def _panel_count(self) -> int:
        return len(self.steps) + (1 if self.solution else 0)

    def _draw_panel(self, ax, index: int) -> None:
        """Panels 0..n-1 are steps; the last panel (if any) is the solution."""
        if index < len(self.steps):
            self.draw_step(ax, self.steps[index], title_prefix=f"{index + 1}. ")
        else:
            self.draw_solution(ax)

    def _equation_lines(self, max_chars: int) -> list[str]:
        """The original system as text lines, e.g. '2x + 3y = 8   |   x - y = 1'."""
        equations = []
        for row in self.steps[0].matrix:
            terms = []
            for coef, name in zip(row[:-1], self.variables):
                if coef == 0:
                    continue
                magnitude = abs(coef)
                text = "" if magnitude == 1 else format_number(magnitude, self.precision)
                if isinstance(magnitude, Fraction) and magnitude.denominator != 1:
                    text = f"({text})"
                terms.append(("-" if coef < 0 else "+", f"{text}{name}"))
            if terms:
                sign, first = terms[0]
                left = ("-" if sign == "-" else "") + first
                for sign, term in terms[1:]:
                    left += f" {sign} {term}"
            else:
                left = "0"
            equations.append(f"{left} = {format_number(row[-1], self.precision)}")

        lines, current = [], ""
        for eq in equations:
            candidate = eq if not current else f"{current}      |      {eq}"
            if current and len(candidate) > max_chars:
                lines.append(current)
                current = eq
            else:
                current = candidate
        lines.append(current)
        return lines

    def _build_figure(self, plt, columns: int, center_last_row: bool = True):

        from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Patch

        total = self._panel_count()
        columns = max(1, min(columns, total))
        rows = math.ceil(total / columns)

        fig_w = 5.6 * columns
        equation_lines = self._equation_lines(max_chars=int(fig_w * 7.5))
        top_in = 1.95 + 0.3 * len(equation_lines)   # title block + room for card headers
        bottom_in = 1.1                              # legend
        fig_h = 4.4 * rows + (top_in - 0.9) + (bottom_in - 0.3)

        fig = plt.figure(figsize=(fig_w, fig_h), facecolor=PAGE_BG)
        grid = fig.add_gridspec(
            rows, columns * 2,
            hspace=0.45, wspace=0.9,
            left=0.45 / fig_w, right=1 - 0.45 / fig_w,
            top=1 - top_in / fig_h, bottom=bottom_in / fig_h,
        )

        in_last_row = total - (rows - 1) * columns
        axes = []
        for index in range(total):
            row, col = divmod(index, columns)
            offset = 0
            if center_last_row and row == rows - 1 and in_last_row < columns:
                offset = columns - in_last_row   # (empty panels * 2 units) / 2
            ax = fig.add_subplot(grid[row, offset + 2 * col: offset + 2 * col + 2])
            self._draw_panel(ax, index)
            ax.apply_aspect()                    # final position after aspect="equal"
            axes.append((row, ax))

        # Rounded card + soft shadow behind each panel, arrows between neighbours.
        pad_x, pad_bottom, pad_top = 0.2, 0.15, 0.7    # inches
        radius = 0.22 / fig_w
        squeeze = fig_w / fig_h                        # keeps the corners circular

        def card(x, y, w, h, **kwargs):
            fig.add_artist(FancyBboxPatch(
                (x, y), w, h, transform=fig.transFigure,
                boxstyle=f"round,pad=0,rounding_size={radius}",
                mutation_aspect=squeeze, **kwargs))

        cards = []
        for row, ax in axes:
            box = ax.get_position()
            x0 = box.x0 - pad_x / fig_w
            y0 = box.y0 - pad_bottom / fig_h
            width = box.width + 2 * pad_x / fig_w
            height = box.height + (pad_bottom + pad_top) / fig_h
            card(x0 + 0.05 / fig_w, y0 - 0.06 / fig_h, width, height,
                facecolor=CARD_SHADOW, edgecolor="none", zorder=-2)
            card(x0, y0, width, height,
                facecolor=CARD_BG, edgecolor=CARD_EDGE, linewidth=1.2, zorder=-1)
            cards.append((row, x0, width, box))

        for (row_a, xa, wa, box_a), (row_b, xb, _, _) in zip(cards, cards[1:]):
            if row_a != row_b:
                continue                          # numbering carries the order across rows
            y_mid = box_a.y0 + box_a.height / 2
            fig.add_artist(FancyArrowPatch(
                (xa + wa + 0.1 / fig_w, y_mid), (xb - 0.1 / fig_w, y_mid),
                transform=fig.transFigure, arrowstyle="-|>", mutation_scale=22,
                color=ARROW, linewidth=2.4, zorder=2))

        # Title + the original system.
        fig.text(0.5, 1 - 0.55 / fig_h, self.title, ha="center", va="center",
                fontsize=20, fontweight="bold", color=INK)
        for n, line in enumerate(equation_lines):
            fig.text(0.5, 1 - (1.05 + 0.3 * n) / fig_h, line, ha="center", va="center",
                    fontsize=12.5, color=MUTED, family="monospace")

        # Color legend.
        handles = [
            Patch(facecolor=PIVOT_COLOR, label="Pivot"),
            Patch(facecolor=PIVOT_ROW_COLOR, label="Row used to eliminate"),
            Patch(facecolor=TARGET_COLOR, label="Row being changed"),
            Patch(facecolor=SWAP_COLOR, label="Swapped rows"),
        ]
        fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False,
                fontsize=11, labelcolor=INK, handlelength=1.4, handleheight=1.1,
                columnspacing=2.2, bbox_to_anchor=(0.5, 0.25 / fig_h))
        return fig