"""
Theme — clean dark palette with a rose/pink accent.
"""

# ── Colour Palette ─────────────────────────────────────────────────────────
COLORS = {
    # Backgrounds
    "bg":               "#18181F",
    "bg_alt":           "#1E1E28",
    "surface":          "#252535",
    "surface_hover":    "#2C2C42",
    "surface_light":    "#32324C",
    # Borders
    "border":           "#38384E",
    "border_focus":     "#C4587A",
    # Rose/pink accent
    "accent":           "#E08098",
    "accent_hover":     "#C4587A",
    "accent_pressed":   "#A44060",
    "accent_dim":       "#8A3858",
    "accent_bg":        "rgba(196, 88, 122, 0.18)",
    "accent_bg_solid":  "#2C1E28",
    # Text
    "text":             "#E2E2EE",
    "text_secondary":   "#9494A8",
    "text_muted":       "#5A5A72",
    "text_on_accent":   "#FFFFFF",
    # Semantic
    "success":          "#5BB880",
    "error":            "#E85468",
    "error_bg":         "#321420",
    "error_border":     "#622032",
    "warning":          "#E8A040",
    # Disabled
    "disabled_bg":      "#222234",
    "disabled_text":    "#464660",
}

# ── Operation metadata ─────────────────────────────────────────────────────
OPERATION_INFO = {
    "Addition": {
        "symbol": "+",
        "desc": "Adds two matrices element-by-element. Both must have identical dimensions (m×n).",
        "formula": "C[i][j] = A[i][j] + B[i][j]",
        "needs": "Two matrices with identical dimensions",
    },
    "Subtraction": {
        "symbol": "−",
        "desc": "Subtracts each element of B from the corresponding element of A. Both must have identical dimensions.",
        "formula": "C[i][j] = A[i][j] − B[i][j]",
        "needs": "Two matrices with identical dimensions",
    },
    "Scalar ×": {
        "symbol": "k·A",
        "desc": "Multiplies every element of a matrix by a single number (scalar k). Works for any matrix size.",
        "formula": "C[i][j] = k × A[i][j]",
        "needs": "Matrix A and a scalar value k",
    },
    "Multiply": {
        "symbol": "A×B",
        "desc": "Matrix multiplication via dot products of rows and columns. A must have as many columns as B has rows.",
        "formula": "C[i][j] = Σ A[i][k] × B[k][j]",
        "needs": "A's columns = B's rows  (A is m×n, B is n×p → result m×p)",
    },
    "Transpose": {
        "symbol": "Aᵀ",
        "desc": "Flips a matrix over its diagonal. Rows become columns and columns become rows.",
        "formula": "Aᵀ[i][j] = A[j][i]",
        "needs": "Any matrix A  (m×n → n×m)",
    },
    "Rank": {
        "symbol": "ρ(A)",
        "desc": "The maximum number of linearly independent rows (or columns) in the matrix.",
        "formula": "rank(A) = number of non-zero pivot rows in row echelon form",
        "needs": "Any matrix A",
    },
    "Determinant": {
        "symbol": "det",
        "desc": "A scalar value encoding the matrix's linear transformation scaling. Zero det means singular (non-invertible).",
        "formula": "2×2: det = ad − bc",
        "needs": "Square matrix (rows = cols)",
    },
    "Minor": {
        "symbol": "M",
        "desc": "Each minor M[i][j] is the determinant of the sub-matrix with row i and column j removed.",
        "formula": "M[i][j] = det(sub-matrix without row i, col j)",
        "needs": "Square matrix, at least 2×2",
    },
    "Cofactor": {
        "symbol": "C",
        "desc": "C[i][j] = (−1)^(i+j) × M[i][j]. The cofactor matrix is used to compute the adjugate and the inverse.",
        "formula": "C[i][j] = (−1)^(i+j) × M[i][j]",
        "needs": "Square matrix, at least 2×2",
    },
    "Inverse": {
        "symbol": "A⁻¹",
        "desc": "The inverse satisfies A × A⁻¹ = I. Exists only when det(A) ≠ 0.",
        "formula": "A⁻¹ = (1/det(A)) × adj(A)",
        "needs": "Square matrix with det(A) ≠ 0",
    },
}

_C = COLORS

# ── Global Stylesheet ─────────────────────────────────────────────────────
GLOBAL_STYLE = f"""

* {{
    font-family: 'Segoe UI', 'SF Pro Text', 'Helvetica Neue', Arial, sans-serif;
    box-sizing: border-box;
}}

QMainWindow, QWidget#centralWidget {{
    background-color: {_C['bg']};
}}

/* ── Scroll Areas ─────────────────────────── */
QScrollArea {{
    border: none;
    background: transparent;
}}
QScrollArea > QWidget > QWidget {{
    background: transparent;
}}
QScrollBar:vertical {{
    background: {_C['bg_alt']};
    width: 6px;
    border-radius: 3px;
    margin: 0px;
}}
QScrollBar::handle:vertical {{
    background: {_C['border']};
    border-radius: 3px;
    min-height: 24px;
}}
QScrollBar::handle:vertical:hover {{
    background: {_C['accent']};
}}
QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {{
    height: 0px;
    border: none;
}}
QScrollBar::add-page:vertical,
QScrollBar::sub-page:vertical {{
    background: none;
}}
QScrollBar:horizontal {{
    background: {_C['bg_alt']};
    height: 6px;
    border-radius: 3px;
    margin: 0px;
}}
QScrollBar::handle:horizontal {{
    background: {_C['border']};
    border-radius: 3px;
    min-width: 24px;
}}
QScrollBar::handle:horizontal:hover {{
    background: {_C['accent']};
}}
QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal {{
    width: 0px;
    border: none;
}}

/* ── Labels ──────────────────────────────── */
QLabel {{
    color: {_C['text']};
    background: transparent;
}}
QLabel#sectionTitle {{
    font-size: 14px;
    font-weight: 600;
    color: {_C['accent']};
    padding: 2px 0px;
}}
QLabel#infoLabel {{
    font-size: 12px;
    color: {_C['text_secondary']};
    padding: 8px 12px;
    background: {_C['bg_alt']};
    border-radius: 6px;
    border: 1px solid {_C['border']};
    line-height: 1.6;
}}

/* ── Line Edits ──────────────────────────── */
QLineEdit {{
    background: {_C['surface']};
    border: 1.5px solid {_C['border']};
    border-radius: 6px;
    padding: 5px 8px;
    font-size: 13px;
    font-weight: 500;
    color: {_C['text']};
    selection-background-color: {_C['accent_bg_solid']};
}}
QLineEdit:focus {{
    border-color: {_C['accent']};
    background: {_C['surface_hover']};
}}
QLineEdit:disabled {{
    background: {_C['disabled_bg']};
    color: {_C['disabled_text']};
    border-color: {_C['disabled_bg']};
}}

/* ── Spin Boxes ──────────────────────────── */
QSpinBox {{
    background: {_C['surface']};
    border: 1.5px solid {_C['border']};
    border-radius: 6px;
    padding: 4px 8px;
    font-size: 13px;
    font-weight: 500;
    color: {_C['text']};
    min-width: 64px;
}}
QSpinBox:focus {{
    border-color: {_C['accent']};
}}
QSpinBox::up-button, QSpinBox::down-button {{
    width: 18px;
    border: none;
    background: {_C['surface_hover']};
}}
QSpinBox::up-button:hover, QSpinBox::down-button:hover {{
    background: {_C['accent_bg_solid']};
}}
QSpinBox::up-arrow {{
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-bottom: 5px solid {_C['accent']};
    width: 0;
    height: 0;
    image: none;
}}
QSpinBox::down-arrow {{
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid {_C['accent']};
    width: 0;
    height: 0;
    image: none;
}}

/* ── Buttons ─────────────────────────────── */
QPushButton {{
    font-size: 12px;
    font-weight: 500;
    border-radius: 6px;
    padding: 6px 14px;
    border: 1.5px solid {_C['border']};
    background: {_C['surface']};
    color: {_C['text']};
    outline: none;
}}
QPushButton:hover {{
    background: {_C['surface_hover']};
    border-color: {_C['accent']};
    color: {_C['accent']};
}}
QPushButton:pressed {{
    background: {_C['accent_bg_solid']};
    border-color: {_C['accent_hover']};
}}
QPushButton:disabled {{
    background: {_C['disabled_bg']};
    color: {_C['disabled_text']};
    border-color: {_C['disabled_bg']};
}}

QPushButton#primaryBtn {{
    background: {_C['accent_hover']};
    color: #FFFFFF;
    border: none;
    font-weight: 600;
    padding: 8px 20px;
    font-size: 13px;
    border-radius: 6px;
}}
QPushButton#primaryBtn:hover {{
    background: {_C['accent']};
}}
QPushButton#primaryBtn:pressed {{
    background: {_C['accent_pressed']};
}}
QPushButton#primaryBtn:disabled {{
    background: {_C['disabled_bg']};
    color: {_C['disabled_text']};
}}

QPushButton#opBtn {{
    background: {_C['surface']};
    border: 1.5px solid {_C['border']};
    padding: 7px 12px;
    font-size: 12px;
    font-weight: 500;
    border-radius: 6px;
    color: {_C['text']};
}}
QPushButton#opBtn:hover {{
    background: {_C['surface_hover']};
    border-color: {_C['accent']};
    color: {_C['accent']};
}}
QPushButton#opBtn:checked {{
    background: {_C['accent_bg_solid']};
    border-color: {_C['accent']};
    color: {_C['accent']};
    font-weight: 600;
}}
QPushButton#opBtn:disabled {{
    background: {_C['disabled_bg']};
    color: {_C['disabled_text']};
    border-color: {_C['disabled_bg']};
}}

QPushButton#clearBtn {{
    background: transparent;
    border: 1.5px solid {_C['error_border']};
    color: {_C['error']};
    font-weight: 500;
    font-size: 11px;
    padding: 5px 12px;
    border-radius: 6px;
}}
QPushButton#clearBtn:hover {{
    background: {_C['error_bg']};
    border-color: {_C['error']};
}}
QPushButton#clearBtn:pressed {{
    background: #401828;
}}

QPushButton#zeroBtn {{
    background: transparent;
    border: 1.5px solid {_C['border']};
    color: {_C['text_secondary']};
    font-size: 11px;
    padding: 4px 10px;
    border-radius: 5px;
}}
QPushButton#zeroBtn:hover {{
    border-color: {_C['text_secondary']};
    color: {_C['text']};
    background: {_C['surface']};
}}

/* ── Group Boxes ─────────────────────────── */
QGroupBox {{
    font-size: 12px;
    font-weight: 600;
    color: {_C['text_secondary']};
    border: 1px solid {_C['border']};
    border-radius: 8px;
    margin-top: 10px;
    padding: 12px 8px 8px 8px;
    background: {_C['surface']};
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 2px 10px;
    background: {_C['surface']};
    border-radius: 4px;
    color: {_C['accent']};
}}

/* ── Splitter ────────────────────────────── */
QSplitter::handle {{
    background: {_C['border']};
    width: 1px;
    height: 1px;
}}
QSplitter::handle:hover {{
    background: {_C['accent']};
}}

/* ── Message Box ─────────────────────────── */
QMessageBox {{
    background-color: {_C['surface']};
}}
QMessageBox QLabel {{
    color: {_C['text']};
    font-size: 13px;
    min-width: 300px;
}}
QMessageBox QPushButton {{
    min-width: 72px;
}}

/* ── Frames / Cards ──────────────────────── */
QFrame#card {{
    background: {_C['surface']};
    border: 1px solid {_C['border']};
    border-radius: 10px;
}}
"""