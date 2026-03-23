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
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QSpinBox, QLineEdit, QSplitter, QScrollArea,
    QGroupBox,
)
from PyQt6.QtCore import Qt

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
    "Scalar ×":     ("scalar", MatrixEngine.scalar_multiply),
    "Multiply":     ("two", MatrixEngine.multiply),
    "Transpose":    ("one", MatrixEngine.transpose),
    "Rank":         ("one", MatrixEngine.rank),
    "Determinant":  ("one", MatrixEngine.determinant),
    "Minor":        ("one", MatrixEngine.minor_matrix),
    "Cofactor":     ("one", MatrixEngine.cofactor_matrix),
    "Inverse":      ("one", MatrixEngine.inverse),
}

_OP_ORDER = [
    "Addition", "Subtraction", "Scalar ×", "Multiply",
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

        # Dimension controls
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

        # Matrix inputs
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
        # 1. EARLY VALIDATION: Block non-square grids before they can type numbers
        if name in ["Determinant", "Inverse", "Minor", "Cofactor"]:
            r = self._spin_a_rows.value()
            c = self._spin_a_cols.value()
            if r != c:
                show_error_dialog(self, "Dimension Error", f"This operation is not possible.\n\n{name} requires a square matrix (rows = cols).\n\nAuto-adjusting Matrix A to {r}×{r}.")
                self._spin_a_cols.setValue(r)
                self._matrix_a.set_size(r, r)
            elif name in ["Minor", "Cofactor"] and r < 2:
                show_error_dialog(self, "Dimension Error", f"This operation is not possible.\n\n{name} requires a square matrix of at least 2×2.\n\nAuto-adjusting Matrix A to 2×2.")
                self._spin_a_rows.setValue(2)
                self._spin_a_cols.setValue(2)
                self._matrix_a.set_size(2, 2)

        self._current_op = name
        for n, btn in self._op_buttons.items():
            btn.setChecked(n == name)

        info = OPERATION_INFO.get(name, {})
        mode = _OP_MAP[name][0]

        desc = info.get("desc", "")
        formula = info.get("formula", "")
        needs = info.get("needs", "")
        self._op_info_label.setText(
            f"<b>{name}</b><br/>{desc}<br/><i>Formula:</i> {formula}<br/><i>Needs:</i> {needs}"
        )
        self._op_info_label.show()

        # Show warnings before users enter digits
        r = self._spin_a_rows.value()
        c = self._spin_a_cols.value()
        
        if name in ["Determinant", "Inverse", "Minor", "Cofactor"]:
            if name in ["Minor", "Cofactor"]:
                if r < 2 or c < 2:
                    self._matrix_a.show_warning(f"⚠ {name} requires a square matrix of at least 2×2. Current: {r}×{c}")
                elif r != c:
                    self._matrix_a.show_warning(f"⚠ {name} requires a square matrix (rows = cols). Current: {r}×{c}")
                else:
                    self._matrix_a.hide_warning()
            else:
                if r != c:
                    self._matrix_a.show_warning(f"⚠ {name} requires a square matrix (rows = cols). Current: {r}×{c}")
                else:
                    self._matrix_a.hide_warning()
        else:
            self._matrix_a.hide_warning()

        if mode == "two":
            self._matrix_b.show()
            self._dim_b_group.show()
        else:
            self._matrix_b.hide()
            self._dim_b_group.hide()
            self._matrix_b.hide_warning()

        self._scalar_group.setVisible(mode == "scalar")
        self._update_compute_state()

    # ── Dimension controls ────────────────────────────────────────────
    def _apply_dimensions(self):
        self._apply_dimensions_a()
        self._apply_dimensions_b()

    def _apply_dimensions_a(self):
        r = self._spin_a_rows.value()
        c = self._spin_a_cols.value()
        
        # 2. EARLY VALIDATION: Stop user from applying non-square sizes for square operations
        if self._current_op in ["Determinant", "Inverse", "Minor", "Cofactor"]:
            if r != c:
                show_error_dialog(self, "Dimension Error", f"This operation is not possible.\n\n{self._current_op} requires a square matrix (rows = cols).")
                return  # Abort drawing the grid entirely!
            if self._current_op in ["Minor", "Cofactor"] and (r < 2 or c < 2):
                show_error_dialog(self, "Dimension Error", f"This operation is not possible.\n\n{self._current_op} requires a square matrix of at least 2×2.")
                return  # Abort drawing the grid entirely!
        
        # Validate compatibility with Matrix B for two-matrix operations
        if self._current_op and _OP_MAP[self._current_op][0] == "two":
            r_b = self._spin_b_rows.value()
            c_b = self._spin_b_cols.value()
            
            if self._current_op in ["Addition", "Subtraction"]:
                # Addition and Subtraction require matching dimensions
                if r != r_b or c != c_b:
                    show_error_dialog(self, "Dimension Error", 
                        f"This operation is not possible.\n\n{self._current_op} requires both matrices to have the same dimensions.\n\n"
                        f"Matrix A: {r}×{c}\nMatrix B: {r_b}×{c_b}")
                    return
            elif self._current_op == "Multiply":
                # Multiplication requires A's columns to match B's rows
                if c != r_b:
                    show_error_dialog(self, "Dimension Error", 
                        f"This operation is not possible.\n\nMatrix multiplication requires A's columns to equal B's rows.\n\n"
                        f"Matrix A: {r}×{c} (columns: {c})\nMatrix B: {r_b}×{c_b} (rows: {r_b})")
                    return

        self._matrix_a.set_size(r, c)
        
        # Show warning if dimensions don't match operation requirements
        if self._current_op in ["Determinant", "Inverse", "Minor", "Cofactor"]:
            if self._current_op in ["Minor", "Cofactor"]:
                if r < 2 or c < 2:
                    self._matrix_a.show_warning(f"⚠ {self._current_op} requires a square matrix of at least 2×2. Current: {r}×{c}")
                elif r != c:
                    self._matrix_a.show_warning(f"⚠ {self._current_op} requires a square matrix (rows = cols). Current: {r}×{c}")
                else:
                    self._matrix_a.hide_warning()
            else:
                if r != c:
                    self._matrix_a.show_warning(f"⚠ {self._current_op} requires a square matrix (rows = cols). Current: {r}×{c}")
                else:
                    self._matrix_a.hide_warning()
        else:
            self._matrix_a.hide_warning()
        
        self._update_compute_state()

    def _apply_dimensions_b(self):
        if self._current_op and _OP_MAP[self._current_op][0] == "two":
            r_a = self._spin_a_rows.value()
            c_a = self._spin_a_cols.value()
            r_b = self._spin_b_rows.value()
            c_b = self._spin_b_cols.value()
            
            # Validate dimensions based on operation
            if self._current_op in ["Addition", "Subtraction"]:
                # Addition and Subtraction require matching dimensions
                if r_a != r_b or c_a != c_b:
                    show_error_dialog(self, "Dimension Error", 
                        f"This operation is not possible.\n\n{self._current_op} requires both matrices to have the same dimensions.\n\n"
                        f"Matrix A: {r_a}×{c_a}\nMatrix B: {r_b}×{c_b}")
                    return
            elif self._current_op == "Multiply":
                # Multiplication requires A's columns to match B's rows
                if c_a != r_b:
                    show_error_dialog(self, "Dimension Error", 
                        f"This operation is not possible.\n\nMatrix multiplication requires A's columns to equal B's rows.\n\n"
                        f"Matrix A: {r_a}×{c_a} (columns: {c_a})\nMatrix B: {r_b}×{c_b} (rows: {r_b})")
                    return
            
            self._matrix_b.set_size(r_b, c_b)
            
            # Check for warnings
            if self._current_op in ["Addition", "Subtraction"]:
                if r_a != r_b or c_a != c_b:
                    self._matrix_b.show_warning(
                        f"⚠ {self._current_op} requires matching dimensions. A: {r_a}×{c_a}, B: {r_b}×{c_b}")
                else:
                    self._matrix_b.hide_warning()
            elif self._current_op == "Multiply":
                if c_a != r_b:
                    self._matrix_b.show_warning(
                        f"⚠ Multiply requires A's columns ({c_a}) to equal B's rows ({r_b})")
                else:
                    self._matrix_b.hide_warning()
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
            show_error_dialog(self, "Input Error", "Please fill in all cells of Matrix A with valid numbers.")
            return

        result = None
        steps = []

        if mode == "one":
            result, steps = func(A)
        elif mode == "two":
            B = self._matrix_b.get_matrix()
            if B is None:
                show_error_dialog(self, "Input Error", "Please fill in all cells of Matrix B with valid numbers.")
                return
            result, steps = func(A, B)
        elif mode == "scalar":
            txt = self._scalar_input.text().strip()
            if not txt:
                show_error_dialog(self, "Input Error", "Please enter a scalar value (k).")
                return
            try:
                k = float(txt)
            except ValueError:
                show_error_dialog(self, "Input Error", f"'{txt}' is not a valid number for scalar k.")
                return
            result, steps = func(A, k)

        self._chat.set_steps(steps)

        if result is None:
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
        self._apply_dimensions()
        self._scalar_input.clear()