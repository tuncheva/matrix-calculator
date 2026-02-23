"""
Main Window — assembles the full Matrix Calculator UI.

Layout:
    ┌──────────────── Operations bar (FlowLayout) ────────────────┐
    │  [+] [-] [xk] [×] [Aᵀ] [ρ] [det] [M] [C] [A⁻¹]  [Clear] │
    ├──────────────────────────┬───────────────────────────────────┤
    │  Dimension controls      │                                   │
    │  Matrix A   [Matrix B]   │   Chat-style step explanations    │
    │  Scalar k (if needed)    │   (scrollable)                    │
    │  ──────────────────────  │                                   │
    │  Result                  │                                   │
    └──────────────────────────┴───────────────────────────────────┘
"""

from typing import Optional
import numpy as np

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QSpinBox, QLineEdit, QSplitter, QScrollArea,
    QSizePolicy, QGroupBox, QFrame,
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont

from theme import COLORS, OPERATION_INFO
from engine import MatrixEngine
from widgets import (
    FlowLayout, CardFrame, MatrixInputWidget, ResultMatrixWidget,
    ChatStepsWidget, show_error_dialog,
)


# Maps button text to engine method signature
_OP_MAP = {
    "Addition":     ("two", MatrixEngine.add),
    "Subtraction":  ("two", MatrixEngine.subtract),
    "Scalar x":     ("scalar", MatrixEngine.scalar_multiply),
    "Multiply":     ("two", MatrixEngine.multiply),
    "Transpose":    ("one", MatrixEngine.transpose),
    "Rank":         ("one", MatrixEngine.rank),
    "Determinant":  ("one", MatrixEngine.determinant),
    "Minor":        ("one", MatrixEngine.minor_matrix),
    "Cofactor":     ("one", MatrixEngine.cofactor_matrix),
    "Inverse":      ("one", MatrixEngine.inverse),
}

_OP_ORDER = [
    "Addition", "Subtraction", "Scalar x", "Multiply",
    "Transpose", "Rank", "Determinant", "Minor", "Cofactor", "Inverse",
]


class MatrixCalculator(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Matrix Calculator")
        self.setMinimumSize(520, 420)
        self.resize(1100, 700)

        self._current_op: Optional[str] = None

        central = QWidget()
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        # ── Operations bar ────────────────────────────────────────────
        ops_frame = CardFrame()
        ops_layout = FlowLayout(ops_frame, margin=6, h_spacing=6, v_spacing=6)
        self._op_buttons = {}
        for name in _OP_ORDER:
            info = OPERATION_INFO.get(name, {})
            symbol = info.get("symbol", name)
            btn = QPushButton(f" {symbol}  {name} ")
            btn.setObjectName("opBtn")
            btn.setToolTip(info.get("desc", ""))
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, n=name: self._select_operation(n))
            ops_layout.addWidget(btn)
            self._op_buttons[name] = btn

        # Clear button at end
        clear_btn = QPushButton("  ✕  Clear  ")
        clear_btn.setObjectName("clearBtn")
        clear_btn.clicked.connect(self._clear_all)
        ops_layout.addWidget(clear_btn)

        root.addWidget(ops_frame)

        # ── Splitter: left panel | right chat ─────────────────────────
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setChildrenCollapsible(False)

        # --- Left panel (scrollable) ---
        left_scroll = QScrollArea()
        left_scroll.setWidgetResizable(True)
        left_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(6, 6, 6, 6)
        left_layout.setSpacing(10)
        left_scroll.setWidget(left_widget)

        # Operation info label
        self._op_info_label = QLabel("")
        self._op_info_label.setWordWrap(True)
        self._op_info_label.setStyleSheet(
            f"color: {COLORS['text_secondary']}; font-size: 12px;"
            f" padding: 6px 10px; background: {COLORS['bg_alt']};"
            f" border-radius: 6px; border: 1px solid {COLORS['border']};"
        )
        self._op_info_label.hide()
        left_layout.addWidget(self._op_info_label)

        # Dimension controls — two independent groups, stacked vertically
        # --- Matrix A dimensions ---
        dim_a_group = QGroupBox("Matrix A — Dimensions")
        dim_a_lay = QHBoxLayout(dim_a_group)
        dim_a_lay.setSpacing(6)
        dim_a_lay.setContentsMargins(8, 16, 8, 8)

        dim_a_lay.addWidget(QLabel("Rows"))
        self._spin_a_rows = QSpinBox()
        self._spin_a_rows.setRange(1, 10)
        self._spin_a_rows.setValue(2)
        dim_a_lay.addWidget(self._spin_a_rows)

        dim_a_lay.addWidget(QLabel("Cols"))
        self._spin_a_cols = QSpinBox()
        self._spin_a_cols.setRange(1, 10)
        self._spin_a_cols.setValue(2)
        dim_a_lay.addWidget(self._spin_a_cols)

        apply_a_btn = QPushButton("Apply")
        apply_a_btn.setObjectName("primaryBtn")
        apply_a_btn.clicked.connect(self._apply_dimensions_a)
        dim_a_lay.addWidget(apply_a_btn)
        dim_a_lay.addStretch()

        left_layout.addWidget(dim_a_group)

        # --- Matrix B dimensions ---
        self._dim_b_group = QGroupBox("Matrix B — Dimensions")
        dim_b_lay = QHBoxLayout(self._dim_b_group)
        dim_b_lay.setSpacing(6)
        dim_b_lay.setContentsMargins(8, 16, 8, 8)

        dim_b_lay.addWidget(QLabel("Rows"))
        self._spin_b_rows = QSpinBox()
        self._spin_b_rows.setRange(1, 10)
        self._spin_b_rows.setValue(2)
        dim_b_lay.addWidget(self._spin_b_rows)

        dim_b_lay.addWidget(QLabel("Cols"))
        self._spin_b_cols = QSpinBox()
        self._spin_b_cols.setRange(1, 10)
        self._spin_b_cols.setValue(2)
        dim_b_lay.addWidget(self._spin_b_cols)

        apply_b_btn = QPushButton("Apply")
        apply_b_btn.setObjectName("primaryBtn")
        apply_b_btn.clicked.connect(self._apply_dimensions_b)
        dim_b_lay.addWidget(apply_b_btn)
        dim_b_lay.addStretch()

        left_layout.addWidget(self._dim_b_group)

        # Scalar input
        self._scalar_group = QGroupBox("Scalar (k)")
        scalar_lay = QHBoxLayout(self._scalar_group)
        scalar_lay.setContentsMargins(10, 18, 10, 10)
        self._scalar_input = QLineEdit()
        self._scalar_input.setPlaceholderText("Enter scalar k …")
        self._scalar_input.setMinimumWidth(100)
        scalar_lay.addWidget(self._scalar_input)
        scalar_lay.addStretch()
        self._scalar_group.hide()
        left_layout.addWidget(self._scalar_group)

        # Matrix inputs — stacked vertically so nothing gets clipped
        self._matrix_a = MatrixInputWidget("A")
        left_layout.addWidget(self._matrix_a)

        self._matrix_b = MatrixInputWidget("B")
        left_layout.addWidget(self._matrix_b)

        # Compute button
        self._compute_btn = QPushButton("  ▶  Compute  ")
        self._compute_btn.setObjectName("primaryBtn")
        self._compute_btn.setMinimumHeight(38)
        self._compute_btn.clicked.connect(self._compute)
        left_layout.addWidget(self._compute_btn)

        # Result display
        self._result_widget = ResultMatrixWidget()
        left_layout.addWidget(self._result_widget)

        left_layout.addStretch()
        splitter.addWidget(left_scroll)

        # --- Right panel: chat steps ---
        right_card = CardFrame()
        right_layout = QVBoxLayout(right_card)
        right_layout.setContentsMargins(6, 8, 6, 6)
        right_layout.setSpacing(4)

        title_lbl = QLabel("Step-by-Step Explanation")
        title_lbl.setObjectName("sectionTitle")
        right_layout.addWidget(title_lbl)

        self._chat = ChatStepsWidget()
        right_layout.addWidget(self._chat)

        splitter.addWidget(right_card)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)
        splitter.setSizes([500, 350])

        root.addWidget(splitter, 1)

        # Initial state
        self._select_operation("Addition")
        self._matrix_a.matrixChanged.connect(self._update_compute_state)
        self._matrix_b.matrixChanged.connect(self._update_compute_state)
        self._scalar_input.textChanged.connect(self._update_compute_state)

    # ── Operation selection ───────────────────────────────────────────
    def _select_operation(self, name: str):
        self._current_op = name
        for n, btn in self._op_buttons.items():
            btn.setChecked(n == name)

        info = OPERATION_INFO.get(name, {})
        mode = _OP_MAP[name][0]

        # Info label
        desc = info.get("desc", "")
        formula = info.get("formula", "")
        needs = info.get("needs", "")
        self._op_info_label.setText(
            f"<b>{name}</b><br/>{desc}<br/><i>Formula:</i> {formula}<br/><i>Needs:</i> {needs}"
        )
        self._op_info_label.show()

        # Show/hide matrix B and its dimension controls
        if mode == "two":
            self._matrix_b.show()
            self._dim_b_group.show()
        else:
            self._matrix_b.hide()
            self._dim_b_group.hide()

        # Scalar input
        self._scalar_group.setVisible(mode == "scalar")

        self._update_compute_state()

    # ── Dimension controls ────────────────────────────────────────────
    def _apply_dimensions(self):
        """Apply both A and B dimensions at once."""
        self._apply_dimensions_a()
        self._apply_dimensions_b()

    def _apply_dimensions_a(self):
        r = self._spin_a_rows.value()
        c = self._spin_a_cols.value()
        self._matrix_a.set_size(r, c)
        self._update_compute_state()

    def _apply_dimensions_b(self):
        if self._current_op and _OP_MAP[self._current_op][0] == "two":
            r = self._spin_b_rows.value()
            c = self._spin_b_cols.value()
            self._matrix_b.set_size(r, c)
        else:
            self._matrix_b.set_size(0, 0)
        self._update_compute_state()

    # ── Compute ───────────────────────────────────────────────────────
    def _compute(self):
        if not self._current_op:
            return

        mode, func = _OP_MAP[self._current_op]

        A = self._matrix_a.get_matrix()
        if A is None:
            show_error_dialog(self, "Input Error",
                "Please fill in all cells of Matrix A with valid numbers.")
            return

        result = None
        steps = []

        if mode == "one":
            result, steps = func(A)

        elif mode == "two":
            B = self._matrix_b.get_matrix()
            if B is None:
                show_error_dialog(self, "Input Error",
                    "Please fill in all cells of Matrix B with valid numbers.")
                return
            result, steps = func(A, B)

        elif mode == "scalar":
            txt = self._scalar_input.text().strip()
            if not txt:
                show_error_dialog(self, "Input Error",
                    "Please enter a scalar value (k).")
                return
            try:
                k = float(txt)
            except ValueError:
                show_error_dialog(self, "Input Error",
                    f"'{txt}' is not a valid number for scalar k.")
                return
            result, steps = func(A, k)

        # Show steps in chat panel
        self._chat.set_steps(steps)

        # Show result / error
        if result is None:
            # Error already in steps; also show inline
            err_msg = ""
            for s in steps:
                if s["type"] == "error":
                    err_msg = s["content"]
            if err_msg:
                self._result_widget.show_error(err_msg)
                show_error_dialog(self, "Operation Error", err_msg)
            else:
                self._result_widget.clear()
        elif isinstance(result, np.ndarray):
            self._result_widget.show_matrix(result, f"{self._current_op} — Result")
        elif isinstance(result, (int, float, np.integer, np.floating)):
            self._result_widget.show_scalar(result, f"{self._current_op} — Result")
        else:
            self._result_widget.show_scalar(str(result), f"{self._current_op} — Result")

    # ── UI state helpers ──────────────────────────────────────────────
    def _update_compute_state(self):
        """Enable/disable Compute button based on inputs."""
        if not self._current_op:
            self._compute_btn.setEnabled(False)
            return

        mode = _OP_MAP[self._current_op][0]
        ready = self._matrix_a.is_filled()

        if mode == "two":
            ready = ready and self._matrix_b.is_filled()
        elif mode == "scalar":
            txt = self._scalar_input.text().strip()
            try:
                float(txt)
            except (ValueError, TypeError):
                ready = False

        self._compute_btn.setEnabled(ready)

    def _clear_all(self):
        self._result_widget.clear()
        self._chat.clear()
        self._apply_dimensions()  # Reset grids
        self._scalar_input.clear()
