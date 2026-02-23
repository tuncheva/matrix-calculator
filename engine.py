"""
Matrix Engine — performs matrix operations and returns structured,
step-by-step explanations suitable for the chat-style UI.
"""

from typing import List, Dict, Optional, Tuple
import numpy as np


class MatrixEngine:
    """Stateless calculator: every class method returns (result, steps).

    *result* — a numpy array, a scalar, or ``None`` on error.
    *steps*  — a list of dicts, each with keys ``type`` and ``content``.
               Supported types: title, text, matrix, calc, result, error.
    """

    # ── Formatting helpers ────────────────────────────────────────────
    @staticmethod
    def _fmt(v) -> str:
        """Format a numeric value nicely (drop '.0' for ints)."""
        if isinstance(v, (np.integer, int)):
            return str(int(v))
        if isinstance(v, (np.floating, float)):
            if v == int(v):
                return str(int(v))
            return f"{v:.6g}"
        return str(v)

    @staticmethod
    def _matrix_str(m: np.ndarray) -> str:
        """Pretty-print a matrix as aligned rows with brackets."""
        rows, cols = m.shape
        formatted = [[MatrixEngine._fmt(m[i, j]) for j in range(cols)] for i in range(rows)]
        col_widths = [max(len(formatted[i][j]) for i in range(rows)) for j in range(cols)]
        lines = []
        for i in range(rows):
            entries = "  ".join(formatted[i][j].rjust(col_widths[j]) for j in range(cols))
            bracket_l = "⎡" if i == 0 else ("⎣" if i == rows - 1 else "⎢")
            bracket_r = "⎤" if i == 0 else ("⎦" if i == rows - 1 else "⎥")
            if rows == 1:
                bracket_l, bracket_r = "[", "]"
            lines.append(f"{bracket_l} {entries} {bracket_r}")
        return "\n".join(lines)

    @staticmethod
    def _step(stype: str, content: str) -> Dict[str, str]:
        return {"type": stype, "content": content}

    # ── Addition ──────────────────────────────────────────────────────
    @classmethod
    def add(cls, A: np.ndarray, B: np.ndarray):
        steps: List[Dict[str, str]] = []
        steps.append(cls._step("title", "Step 1 — Verify dimensions"))
        ra, ca = A.shape
        rb, cb = B.shape
        steps.append(cls._step("text", f"A is {ra}×{ca}, B is {rb}×{cb}."))
        if A.shape != B.shape:
            steps.append(cls._step("error", "Dimensions do not match — addition requires identical shapes."))
            return None, steps
        steps.append(cls._step("text", "Dimensions match ✓"))

        steps.append(cls._step("title", "Step 2 — Add element-wise"))
        steps.append(cls._step("text", "C[i][j] = A[i][j] + B[i][j]"))

        rows, cols = A.shape
        calc_lines = []
        for i in range(rows):
            for j in range(cols):
                calc_lines.append(
                    f"C[{i+1},{j+1}] = {cls._fmt(A[i,j])} + {cls._fmt(B[i,j])} = {cls._fmt(A[i,j]+B[i,j])}"
                )
        steps.append(cls._step("calc", "\n".join(calc_lines)))

        C = A + B
        steps.append(cls._step("title", "Step 3 — Result"))
        steps.append(cls._step("result", cls._matrix_str(C)))
        return C, steps

    # ── Subtraction ───────────────────────────────────────────────────
    @classmethod
    def subtract(cls, A: np.ndarray, B: np.ndarray):
        steps: List[Dict[str, str]] = []
        steps.append(cls._step("title", "Step 1 — Verify dimensions"))
        ra, ca = A.shape
        rb, cb = B.shape
        steps.append(cls._step("text", f"A is {ra}×{ca}, B is {rb}×{cb}."))
        if A.shape != B.shape:
            steps.append(cls._step("error", "Dimensions do not match — subtraction requires identical shapes."))
            return None, steps
        steps.append(cls._step("text", "Dimensions match ✓"))

        steps.append(cls._step("title", "Step 2 — Subtract element-wise"))
        steps.append(cls._step("text", "C[i][j] = A[i][j] − B[i][j]"))

        rows, cols = A.shape
        calc_lines = []
        for i in range(rows):
            for j in range(cols):
                calc_lines.append(
                    f"C[{i+1},{j+1}] = {cls._fmt(A[i,j])} − {cls._fmt(B[i,j])} = {cls._fmt(A[i,j]-B[i,j])}"
                )
        steps.append(cls._step("calc", "\n".join(calc_lines)))

        C = A - B
        steps.append(cls._step("title", "Step 3 — Result"))
        steps.append(cls._step("result", cls._matrix_str(C)))
        return C, steps

    # ── Scalar Multiplication ─────────────────────────────────────────
    @classmethod
    def scalar_multiply(cls, A: np.ndarray, k: float):
        steps: List[Dict[str, str]] = []
        steps.append(cls._step("title", "Step 1 — Scalar value"))
        steps.append(cls._step("text", f"k = {cls._fmt(k)}"))

        steps.append(cls._step("title", "Step 2 — Multiply each element"))
        steps.append(cls._step("text", "C[i][j] = k × A[i][j]"))

        rows, cols = A.shape
        calc_lines = []
        for i in range(rows):
            for j in range(cols):
                calc_lines.append(
                    f"C[{i+1},{j+1}] = {cls._fmt(k)} × {cls._fmt(A[i,j])} = {cls._fmt(k*A[i,j])}"
                )
        steps.append(cls._step("calc", "\n".join(calc_lines)))

        C = k * A
        steps.append(cls._step("title", "Step 3 — Result"))
        steps.append(cls._step("result", cls._matrix_str(C)))
        return C, steps

    # ── Matrix Multiplication ─────────────────────────────────────────
    @classmethod
    def multiply(cls, A: np.ndarray, B: np.ndarray):
        steps: List[Dict[str, str]] = []
        steps.append(cls._step("title", "Step 1 — Verify dimensions"))
        ra, ca = A.shape
        rb, cb = B.shape
        steps.append(cls._step("text", f"A is {ra}×{ca}, B is {rb}×{cb}."))
        if ca != rb:
            steps.append(cls._step("error",
                f"Cannot multiply: A columns ({ca}) ≠ B rows ({rb})."))
            return None, steps
        steps.append(cls._step("text", f"A columns ({ca}) = B rows ({rb}) ✓  →  Result is {ra}×{cb}."))

        steps.append(cls._step("title", "Step 2 — Compute dot products"))
        steps.append(cls._step("text", "C[i][j] = Σ A[i][k] × B[k][j]"))

        C = A @ B
        calc_lines = []
        for i in range(ra):
            for j in range(cb):
                terms = " + ".join(
                    f"{cls._fmt(A[i,k])}×{cls._fmt(B[k,j])}"
                    for k in range(ca)
                )
                calc_lines.append(f"C[{i+1},{j+1}] = {terms} = {cls._fmt(C[i,j])}")
        steps.append(cls._step("calc", "\n".join(calc_lines)))

        steps.append(cls._step("title", "Step 3 — Result"))
        steps.append(cls._step("result", cls._matrix_str(C)))
        return C, steps

    # ── Transpose ─────────────────────────────────────────────────────
    @classmethod
    def transpose(cls, A: np.ndarray):
        steps: List[Dict[str, str]] = []
        r, c = A.shape
        steps.append(cls._step("title", "Step 1 — Original matrix"))
        steps.append(cls._step("matrix", cls._matrix_str(A)))
        steps.append(cls._step("text", f"Original is {r}×{c}. Transposed will be {c}×{r}."))

        steps.append(cls._step("title", "Step 2 — Swap rows and columns"))
        steps.append(cls._step("text", "Aᵀ[i][j] = A[j][i]"))

        T = A.T
        calc_lines = []
        for i in range(c):
            for j in range(r):
                calc_lines.append(f"Aᵀ[{i+1},{j+1}] = A[{j+1},{i+1}] = {cls._fmt(T[i,j])}")
        steps.append(cls._step("calc", "\n".join(calc_lines)))

        steps.append(cls._step("title", "Step 3 — Result"))
        steps.append(cls._step("result", cls._matrix_str(T)))
        return T, steps

    # ── Rank ──────────────────────────────────────────────────────────
    @classmethod
    def rank(cls, A: np.ndarray):
        steps: List[Dict[str, str]] = []
        steps.append(cls._step("title", "Step 1 — Original matrix"))
        steps.append(cls._step("matrix", cls._matrix_str(A)))

        steps.append(cls._step("title", "Step 2 — Row reduce (conceptual)"))
        steps.append(cls._step("text",
            "Convert to row echelon form and count non-zero rows.\n"
            "(Using numpy.linalg.matrix_rank internally.)"))

        r = int(np.linalg.matrix_rank(A))
        steps.append(cls._step("title", "Step 3 — Result"))
        steps.append(cls._step("result", f"rank(A) = {r}"))
        return r, steps

    # ── Determinant ───────────────────────────────────────────────────
    @classmethod
    def determinant(cls, A: np.ndarray):
        steps: List[Dict[str, str]] = []
        r, c = A.shape
        steps.append(cls._step("title", "Step 1 — Verify square"))
        if r != c:
            steps.append(cls._step("error", f"Matrix is {r}×{c} — determinant requires a square matrix."))
            return None, steps
        steps.append(cls._step("text", f"Matrix is {r}×{c} (square) ✓"))

        steps.append(cls._step("title", "Step 2 — Compute determinant"))
        if r == 1:
            d = A[0, 0]
            steps.append(cls._step("calc", f"det = {cls._fmt(d)}  (1×1 matrix)"))
        elif r == 2:
            a, b, cc, d_ = A[0,0], A[0,1], A[1,0], A[1,1]
            d = a*d_ - b*cc
            steps.append(cls._step("text", "For 2×2: det = a·d − b·c"))
            steps.append(cls._step("calc",
                f"det = {cls._fmt(a)}×{cls._fmt(d_)} − {cls._fmt(b)}×{cls._fmt(cc)}\n"
                f"    = {cls._fmt(a*d_)} − {cls._fmt(b*cc)}\n"
                f"    = {cls._fmt(d)}"))
        elif r == 3:
            steps.append(cls._step("text", "For 3×3: Expanding along the first row (cofactor expansion)."))
            d = float(np.linalg.det(A))
            calc_lines = []
            for j in range(3):
                sign = "+" if j % 2 == 0 else "−"
                minor = np.delete(np.delete(A, 0, axis=0), j, axis=1)
                mdet = float(np.linalg.det(minor))
                calc_lines.append(
                    f"{sign} {cls._fmt(A[0,j])} × det(M₀{j+1}) = {sign} {cls._fmt(A[0,j])} × {cls._fmt(mdet)} = {cls._fmt((-1)**j * A[0,j] * mdet)}"
                )
            calc_lines.append(f"\ndet(A) = {cls._fmt(d)}")
            steps.append(cls._step("calc", "\n".join(calc_lines)))
        else:
            d = float(np.linalg.det(A))
            steps.append(cls._step("text",
                f"For {r}×{r}: Using LU decomposition (numpy).\n"
                f"(Manual cofactor expansion is expensive for large matrices.)"))
            steps.append(cls._step("calc", f"det(A) = {cls._fmt(d)}"))

        steps.append(cls._step("title", "Step 3 — Result"))
        steps.append(cls._step("result", f"det(A) = {cls._fmt(d)}"))
        return d, steps

    # ── Minor Matrix ──────────────────────────────────────────────────
    @classmethod
    def minor_matrix(cls, A: np.ndarray):
        steps: List[Dict[str, str]] = []
        r, c = A.shape
        steps.append(cls._step("title", "Step 1 — Verify square"))
        if r != c:
            steps.append(cls._step("error", f"Matrix is {r}×{c} — minor matrix requires a square matrix."))
            return None, steps
        steps.append(cls._step("text", f"Matrix is {r}×{c} (square) ✓"))

        steps.append(cls._step("title", "Step 2 — Compute minors"))
        steps.append(cls._step("text", "M[i][j] = determinant of sub-matrix with row i and column j removed."))

        M = np.zeros((r, c))
        calc_lines = []
        for i in range(r):
            for j in range(c):
                sub = np.delete(np.delete(A, i, axis=0), j, axis=1)
                d = float(np.linalg.det(sub))
                M[i, j] = d
                calc_lines.append(f"M[{i+1},{j+1}] = det(sub) = {cls._fmt(d)}")
        steps.append(cls._step("calc", "\n".join(calc_lines)))

        steps.append(cls._step("title", "Step 3 — Minor Matrix"))
        steps.append(cls._step("result", cls._matrix_str(M)))
        return M, steps

    # ── Cofactor Matrix ───────────────────────────────────────────────
    @classmethod
    def cofactor_matrix(cls, A: np.ndarray):
        steps: List[Dict[str, str]] = []
        r, c = A.shape
        steps.append(cls._step("title", "Step 1 — Verify square"))
        if r != c:
            steps.append(cls._step("error", f"Matrix is {r}×{c} — cofactor matrix requires a square matrix."))
            return None, steps
        steps.append(cls._step("text", f"Matrix is {r}×{c} (square) ✓"))

        steps.append(cls._step("title", "Step 2 — Compute cofactors"))
        steps.append(cls._step("text", "C[i][j] = (−1)^(i+j) × M[i][j]"))

        C = np.zeros((r, c))
        calc_lines = []
        for i in range(r):
            for j in range(c):
                sub = np.delete(np.delete(A, i, axis=0), j, axis=1)
                minor_val = float(np.linalg.det(sub))
                sign = (-1) ** (i + j)
                cof = sign * minor_val
                C[i, j] = cof
                sign_str = "+" if sign == 1 else "−"
                calc_lines.append(
                    f"C[{i+1},{j+1}] = ({sign_str}1) × {cls._fmt(minor_val)} = {cls._fmt(cof)}"
                )
        steps.append(cls._step("calc", "\n".join(calc_lines)))

        steps.append(cls._step("title", "Step 3 — Cofactor Matrix"))
        steps.append(cls._step("result", cls._matrix_str(C)))
        return C, steps

    # ── Inverse ───────────────────────────────────────────────────────
    @classmethod
    def inverse(cls, A: np.ndarray):
        steps: List[Dict[str, str]] = []
        r, c = A.shape
        steps.append(cls._step("title", "Step 1 — Verify square"))
        if r != c:
            steps.append(cls._step("error", f"Matrix is {r}×{c} — inverse requires a square matrix."))
            return None, steps
        steps.append(cls._step("text", f"Matrix is {r}×{c} (square) ✓"))

        steps.append(cls._step("title", "Step 2 — Compute determinant"))
        d = float(np.linalg.det(A))
        steps.append(cls._step("calc", f"det(A) = {cls._fmt(d)}"))

        if abs(d) < 1e-12:
            steps.append(cls._step("error", "det(A) = 0  →  Matrix is singular (not invertible)."))
            return None, steps
        steps.append(cls._step("text", f"det(A) = {cls._fmt(d)} ≠ 0  →  Inverse exists ✓"))

        steps.append(cls._step("title", "Step 3 — Compute inverse"))
        steps.append(cls._step("text", "A⁻¹ = (1/det(A)) × adj(A)"))
        if r <= 3:
            # Show cofactor matrix for small matrices
            cof = np.zeros((r, c))
            for i in range(r):
                for j in range(c):
                    sub = np.delete(np.delete(A, i, axis=0), j, axis=1)
                    cof[i, j] = (-1)**(i+j) * float(np.linalg.det(sub))
            adj = cof.T
            steps.append(cls._step("text", "Adjugate (transpose of cofactor matrix):"))
            steps.append(cls._step("matrix", cls._matrix_str(adj)))
            steps.append(cls._step("calc", f"A⁻¹ = (1/{cls._fmt(d)}) × adj(A)"))

        inv = np.linalg.inv(A)
        steps.append(cls._step("title", "Step 4 — Result"))
        steps.append(cls._step("result", cls._matrix_str(inv)))
        return inv, steps
