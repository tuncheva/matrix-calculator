"""
Theme -- dark grey palette with pink accent colour.
"""

# --- Colour Palette ---
COLORS = {
    # Dark backgrounds
    "bg":              "#1B1B22",
    "bg_alt":          "#222230",
    "surface":         "#28283A",
    "surface_hover":   "#30304A",
    "surface_light":   "#343450",
    # Borders
    "border":          "#3A3A52",
    "border_focus":    "#D4627A",
    # Pink accent
    "accent":          "#E88FA5",
    "accent_hover":    "#D4627A",
    "accent_pressed":  "#B84E66",
    "accent_dim":      "#A0506A",
    "accent_bg":       "rgba(212, 98, 122, 0.15)",
    "accent_bg_solid": "#302030",
    # Text
    "text":            "#E4E4F0",
    "text_secondary":  "#9898B0",
    "text_muted":      "#606078",
    "text_on_accent":  "#FFFFFF",
    # Semantic
    "success":         "#5EBD85",
    "error":           "#E8576A",
    "error_bg":        "#351820",
    "error_border":    "#6B2838",
    "warning":         "#E8A54E",
    # Disabled
    "disabled_bg":     "#24243A",
    "disabled_text":   "#484862",
}


# --- Operation Info ---
OPERATION_INFO = {
    "Addition": {
        "symbol": "+",
        "desc": "Matrix Addition adds two matrices element by element.\nBoth matrices must have the same dimensions (m x n).\nThe result is a new matrix where each element equals the sum of the corresponding elements.",
        "formula": "C[i][j] = A[i][j] + B[i][j]",
        "needs": "Two matrices with identical dimensions",
    },
    "Subtraction": {
        "symbol": "-",
        "desc": "Matrix Subtraction subtracts each element of matrix B from the corresponding element of matrix A.\nBoth matrices must share the same dimensions.",
        "formula": "C[i][j] = A[i][j] - B[i][j]",
        "needs": "Two matrices with identical dimensions",
    },
    "Scalar x": {
        "symbol": "xk",
        "desc": "Scalar Multiplication multiplies every element of a matrix by a single number (scalar).\nThe result is a matrix of the same dimensions.",
        "formula": "C[i][j] = k * A[i][j]",
        "needs": "Matrix A and a scalar value k",
    },
    "Multiply": {
        "symbol": "x",
        "desc": "Matrix Multiplication produces a new matrix by taking the dot product of rows of A with columns of B.\nA must have as many columns as B has rows.\n(A is mxn, B is nxp -> result is mxp)",
        "formula": "C[i][j] = Sum A[i][k] * B[k][j]",
        "needs": "A columns must equal B rows",
    },
    "Transpose": {
        "symbol": "AT",
        "desc": "The Transpose flips a matrix over its diagonal.\nRows become columns and columns become rows.\nAn mxn matrix becomes nxm.",
        "formula": "AT[i][j] = A[j][i]",
        "needs": "Any matrix A",
    },
    "Rank": {
        "symbol": "rho",
        "desc": "The Rank is the maximum number of linearly independent rows (or columns).\nIt reveals the dimension of the vector space spanned by the matrix.",
        "formula": "rank(A) = number of non-zero rows in row echelon form",
        "needs": "Any matrix A",
    },
    "Determinant": {
        "symbol": "det",
        "desc": "The Determinant is a scalar from a square matrix.\nIt tells you whether the matrix is invertible (det != 0) and represents the scaling factor of the linear transformation.",
        "formula": "det(A) for 2x2: ad - bc",
        "needs": "Square matrix A (rows = cols)",
    },
    "Minor": {
        "symbol": "M",
        "desc": "A Minor M(i,j) is the determinant of the sub-matrix formed by deleting row i and column j.\nMinors are building blocks for cofactors and the determinant.",
        "formula": "M(i,j) = det(sub-matrix without row i, col j)",
        "needs": "Square matrix A (rows = cols)",
    },
    "Cofactor": {
        "symbol": "C",
        "desc": "Cofactor C(i,j) = (-1)^(i+j) * Minor M(i,j).\nThe matrix of all cofactors is the Cofactor Matrix, which is used to compute the adjugate and the inverse.",
        "formula": "C(i,j) = (-1)^(i+j) * M(i,j)",
        "needs": "Square matrix A (rows = cols)",
    },
    "Inverse": {
        "symbol": "A-1",
        "desc": "The Inverse A-1 satisfies A * A-1 = I (identity).\nIt exists only when det(A) != 0.\nComputed via A-1 = (1/det(A)) * adj(A).",
        "formula": "A-1 = (1/det(A)) * adj(A)",
        "needs": "Square matrix with det(A) != 0",
    },
}


_C = COLORS

# --- Global Stylesheet ---
GLOBAL_STYLE = (
    "* {"
    "  font-family: 'Segoe UI', 'SF Pro Display', 'Helvetica Neue', Arial, sans-serif;"
    "}"
    "QMainWindow, QWidget#centralWidget {"
    f"  background-color: {_C['bg']};"
    "}"

    # Scroll
    "QScrollArea {"
    "  border: none; background: transparent;"
    "}"
    "QScrollArea > QWidget > QWidget {"
    "  background: transparent;"
    "}"
    "QScrollBar:vertical {"
    f"  background: {_C['bg_alt']}; width: 6px; border-radius: 3px; margin: 2px;"
    "}"
    "QScrollBar::handle:vertical {"
    f"  background: {_C['border']}; border-radius: 3px; min-height: 28px;"
    "}"
    "QScrollBar::handle:vertical:hover {"
    f"  background: {_C['accent']};"
    "}"
    "QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }"
    "QScrollBar:horizontal {"
    f"  background: {_C['bg_alt']}; height: 6px; border-radius: 3px; margin: 2px;"
    "}"
    "QScrollBar::handle:horizontal {"
    f"  background: {_C['border']}; border-radius: 3px; min-width: 28px;"
    "}"
    "QScrollBar::handle:horizontal:hover {"
    f"  background: {_C['accent']};"
    "}"
    "QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0px; }"

    # Labels
    "QLabel {"
    f"  color: {_C['text']}; background: transparent;"
    "}"
    "QLabel#sectionTitle {"
    f"  font-size: 15px; font-weight: 600; color: {_C['accent']}; padding: 2px 0;"
    "}"

    # Inputs
    "QLineEdit {"
    f"  background: {_C['surface']}; border: 1.5px solid {_C['border']};"
    f"  border-radius: 6px; padding: 5px 7px; font-size: 14px; font-weight: 500;"
    f"  color: {_C['text']}; selection-background-color: {_C['accent_bg_solid']};"
    "}"
    "QLineEdit:focus {"
    f"  border-color: {_C['accent']};"
    "}"
    "QLineEdit:disabled {"
    f"  background: {_C['disabled_bg']}; color: {_C['disabled_text']}; border-color: {_C['disabled_bg']};"
    "}"

    # Spin Boxes
    "QSpinBox {"
    f"  background: {_C['surface']}; border: 1.5px solid {_C['border']};"
    f"  border-radius: 6px; padding: 4px 8px; font-size: 13px; font-weight: 500;"
    f"  color: {_C['text']}; min-width: 68px;"
    "}"
    "QSpinBox:focus {"
    f"  border-color: {_C['accent']};"
    "}"
    "QSpinBox::up-button, QSpinBox::down-button {"
    f"  width: 18px; border: none; background: {_C['surface_hover']};"
    "}"
    "QSpinBox::up-button:hover, QSpinBox::down-button:hover {"
    f"  background: {_C['accent_bg_solid']};"
    "}"
    "QSpinBox::up-arrow {"
    f"  image: none; border-left: 3px solid transparent; border-right: 3px solid transparent;"
    f"  border-bottom: 4px solid {_C['accent']}; width: 0; height: 0;"
    "}"
    "QSpinBox::down-arrow {"
    f"  image: none; border-left: 3px solid transparent; border-right: 3px solid transparent;"
    f"  border-top: 4px solid {_C['accent']}; width: 0; height: 0;"
    "}"

    # Buttons
    "QPushButton {"
    f"  font-size: 12px; font-weight: 500; border-radius: 6px; padding: 6px 14px;"
    f"  border: 1.5px solid {_C['border']}; background: {_C['surface']}; color: {_C['text']};"
    "}"
    "QPushButton:hover {"
    f"  background: {_C['surface_hover']}; border-color: {_C['accent']}; color: {_C['accent']};"
    "}"
    "QPushButton:pressed {"
    f"  background: {_C['accent_bg_solid']};"
    "}"
    "QPushButton:disabled {"
    f"  background: {_C['disabled_bg']}; color: {_C['disabled_text']}; border-color: {_C['disabled_bg']};"
    "}"

    "QPushButton#primaryBtn {"
    f"  background: {_C['accent_hover']}; color: #FFFFFF; border: none;"
    f"  font-weight: 600; padding: 7px 18px; font-size: 13px; border-radius: 6px;"
    "}"
    "QPushButton#primaryBtn:hover {"
    f"  background: {_C['accent']};"
    "}"
    "QPushButton#primaryBtn:pressed {"
    f"  background: {_C['accent_pressed']};"
    "}"
    "QPushButton#primaryBtn:disabled {"
    f"  background: {_C['disabled_bg']}; color: {_C['disabled_text']};"
    "}"

    "QPushButton#opBtn {"
    f"  background: {_C['surface']}; border: 1.5px solid {_C['border']};"
    f"  padding: 7px 10px; font-size: 12px; font-weight: 600; border-radius: 6px;"
    "}"
    "QPushButton#opBtn:hover {"
    f"  background: {_C['accent_bg_solid']}; border-color: {_C['accent']}; color: {_C['accent']};"
    "}"
    "QPushButton#opBtn:disabled {"
    f"  background: {_C['disabled_bg']}; color: {_C['disabled_text']}; border-color: {_C['disabled_bg']};"
    "}"

    "QPushButton#clearBtn {"
    f"  background: transparent; border: 1.5px solid #8B3040;"
    f"  color: {_C['error']}; font-weight: 500; font-size: 11px; padding: 5px 12px;"
    "}"
    "QPushButton#clearBtn:hover {"
    f"  background: {_C['error_bg']}; border-color: {_C['error']};"
    "}"

    # Group Boxes
    "QGroupBox {"
    f"  font-size: 12px; font-weight: 600; color: {_C['accent']};"
    f"  border: 1px solid {_C['border']}; border-radius: 8px;"
    f"  margin-top: 8px; padding: 14px 8px 8px 8px; background: {_C['surface']};"
    "}"
    "QGroupBox::title {"
    f"  subcontrol-origin: margin; subcontrol-position: top left;"
    f"  padding: 2px 10px; background: {_C['surface']}; border-radius: 4px;"
    "}"

    # Splitter
    "QSplitter::handle {"
    f"  background: {_C['border']}; width: 1px;"
    "}"
    "QSplitter::handle:hover {"
    f"  background: {_C['accent']};"
    "}"

    # Text Edit
    "QTextEdit {"
    f"  background: {_C['bg_alt']}; border: 1px solid {_C['border']};"
    f"  border-radius: 8px; padding: 8px; font-size: 13px; color: {_C['text']};"
    "}"

    # QMessageBox
    "QMessageBox {"
    f"  background-color: {_C['surface']};"
    "}"
    "QMessageBox QLabel {"
    f"  color: {_C['text']}; font-size: 13px; min-width: 320px;"
    "}"
    "QMessageBox QPushButton {"
    "  min-width: 80px;"
    "}"

    # Frames
    "QFrame#card {"
    f"  background: {_C['surface']}; border: 1px solid {_C['border']}; border-radius: 10px;"
    "}"
)
