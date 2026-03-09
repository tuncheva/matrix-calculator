"""
Matrix Engine — performs matrix operations and returns structured,
step-by-step explanations suitable for the chat-style UI.

Every public method returns (result, steps).
  result — numpy array / scalar / None on error
  steps  — list of {"type": str, "content": str}
           types: title | text | matrix | calc | result | error
"""

from typing import List, Dict, Optional
import numpy as np


class MatrixEngine:

    # ── Formatting helpers ────────────────────────────────────────────
    @staticmethod
    def _fmt(v) -> str:
        if isinstance(v, (np.integer, int)):
            return str(int(v))
        if isinstance(v, (np.floating, float)):
            if v == int(v):
                return str(int(v))
            return f"{v:.6g}"
        return str(v)

    @staticmethod
    def _matrix_str(m: np.ndarray) -> str:
        rows, cols = m.shape
        formatted = [
            [MatrixEngine._fmt(m[i, j]) for j in range(cols)]
            for i in range(rows)
        ]
        col_widths = [
            max(len(formatted[i][j]) for i in range(rows))
            for j in range(cols)
        ]
        lines = []
        for i in range(rows):
            entries = "  ".join(
                formatted[i][j].rjust(col_widths[j]) for j in range(cols)
            )
            if rows == 1:
                bl, br = "[", "]"
            elif i == 0:
                bl, br = "\u23a1", "\u23a4"
            elif i == rows - 1:
                bl, br = "\u23a3", "\u23a6"
            else:
                bl, br = "\u23a2", "\u23a5"
            lines.append(f"{bl} {entries} {br}")
        return "\n".join(lines)

    @staticmethod
    def _step(stype: str, content: str) -> Dict[str, str]:
        return {"type": stype, "content": content}

    # ── Validation helpers ────────────────────────────────────────────
    @staticmethod
    def _require_square(A: np.ndarray, op_name: str):
        r, c = A.shape
        if r != c:
            return MatrixEngine._step(
                "error",
                f"This operation is not possible.\n\n"
                f"{op_name} requires a square matrix (rows = cols).\n"
                f"The given matrix is {r}\u00d7{c}."
            )
        return None

    @staticmethod
    def _require_min_2x2(A: np.ndarray, op_name: str):
        r, c = A.shape
        if r < 2 or c < 2:
            return MatrixEngine._step(
                "error",
                f"This operation is not possible.\n\n"
                f"{op_name} requires a square matrix of at least 2\u00d72.\n"
                f"The given matrix is {r}\u00d7{c}."
            )
        return None

    @staticmethod
    def _require_same_shape(A: np.ndarray, B: np.ndarray, op_name: str):
        if A.shape != B.shape:
            ra, ca = A.shape
            rb, cb = B.shape
            return MatrixEngine._step(
                "error",
                f"This operation is not possible.\n\n"
                f"{op_name} requires both matrices to have identical dimensions.\n"
                f"A is {ra}\u00d7{ca} but B is {rb}\u00d7{cb}."
            )
        return None

    @staticmethod
    def _require_mult_compatible(A: np.ndarray, B: np.ndarray):
        ra, ca = A.shape
        rb, cb = B.shape
        if ca != rb:
            return MatrixEngine._step(
                "error",
                f"This operation is not possible.\n\n"
                f"Matrix multiplication requires A-columns = B-rows.\n"
                f"A is {ra}\u00d7{ca} (columns = {ca}),  "
                f"B is {rb}\u00d7{cb} (rows = {rb})."
            )
        return None

    # ── Addition ──────────────────────────────────────────────────────
    @classmethod
    def add(cls, A: np.ndarray, B: np.ndarray):
        steps: List[Dict[str, str]] = []
        steps.append(cls._step("title", "Step 1 \u2014 Verify dimensions"))
        ra, ca = A.shape; rb, cb = B.shape
        steps.append(cls._step("text", f"A is {ra}\u00d7{ca},  B is {rb}\u00d7{cb}."))

        err = cls._require_same_shape(A, B, "Addition")
        if err:
            steps.append(err)
            return None, steps
        steps.append(cls._step("text", "Dimensions match \u2713"))

        steps.append(cls._step("title", "Step 2 \u2014 Add element-wise"))
        steps.append(cls._step("text", "C[i][j] = A[i][j] + B[i][j]"))

        rows, cols = A.shape
        lines = []
        for i in range(rows):
            for j in range(cols):
                a, b = A[i, j], B[i, j]
                lines.append(
                    f"C[{i+1},{j+1}] = {cls._fmt(a)} + {cls._fmt(b)} = {cls._fmt(a+b)}"
                )
        steps.append(cls._step("calc", "\n".join(lines)))

        C = A + B
        steps.append(cls._step("title", "Step 3 \u2014 Result"))
        steps.append(cls._step("result", cls._matrix_str(C)))
        return C, steps

    # ── Subtraction ───────────────────────────────────────────────────
    @classmethod
    def subtract(cls, A: np.ndarray, B: np.ndarray):
        steps: List[Dict[str, str]] = []
        steps.append(cls._step("title", "Step 1 \u2014 Verify dimensions"))
        ra, ca = A.shape; rb, cb = B.shape
        steps.append(cls._step("text", f"A is {ra}\u00d7{ca},  B is {rb}\u00d7{cb}."))

        err = cls._require_same_shape(A, B, "Subtraction")
        if err:
            steps.append(err)
            return None, steps
        steps.append(cls._step("text", "Dimensions match \u2713"))

        steps.append(cls._step("title", "Step 2 \u2014 Subtract element-wise"))
        steps.append(cls._step("text", "C[i][j] = A[i][j] \u2212 B[i][j]"))

        rows, cols = A.shape
        lines = []
        for i in range(rows):
            for j in range(cols):
                a, b = A[i, j], B[i, j]
                lines.append(
                    f"C[{i+1},{j+1}] = {cls._fmt(a)} \u2212 {cls._fmt(b)} = {cls._fmt(a-b)}"
                )
        steps.append(cls._step("calc", "\n".join(lines)))

        C = A - B
        steps.append(cls._step("title", "Step 3 \u2014 Result"))
        steps.append(cls._step("result", cls._matrix_str(C)))
        return C, steps

    # ── Scalar Multiplication ─────────────────────────────────────────
    @classmethod
    def scalar_multiply(cls, A: np.ndarray, k: float):
        steps: List[Dict[str, str]] = []
        steps.append(cls._step("title", "Step 1 \u2014 Scalar value"))
        steps.append(cls._step("text", f"k = {cls._fmt(k)}"))

        steps.append(cls._step("title", "Step 2 \u2014 Multiply each element"))
        steps.append(cls._step("text", "C[i][j] = k \u00d7 A[i][j]"))

        rows, cols = A.shape
        lines = []
        for i in range(rows):
            for j in range(cols):
                lines.append(
                    f"C[{i+1},{j+1}] = {cls._fmt(k)} \u00d7 {cls._fmt(A[i,j])}"
                    f" = {cls._fmt(k * A[i,j])}"
                )
        steps.append(cls._step("calc", "\n".join(lines)))

        C = k * A
        steps.append(cls._step("title", "Step 3 \u2014 Result"))
        steps.append(cls._step("result", cls._matrix_str(C)))
        return C, steps

    # ── Matrix Multiplication ─────────────────────────────────────────
    @classmethod
    def multiply(cls, A: np.ndarray, B: np.ndarray):
        steps: List[Dict[str, str]] = []
        steps.append(cls._step("title", "Step 1 \u2014 Verify dimensions"))
        ra, ca = A.shape; rb, cb = B.shape
        steps.append(cls._step("text", f"A is {ra}\u00d7{ca},  B is {rb}\u00d7{cb}."))

        err = cls._require_mult_compatible(A, B)
        if err:
            steps.append(err)
            return None, steps
        steps.append(cls._step("text",
            f"A-columns ({ca}) = B-rows ({rb}) \u2713  \u2192  result will be {ra}\u00d7{cb}."))

        steps.append(cls._step("title", "Step 2 \u2014 Compute dot products"))
        steps.append(cls._step("text", "C[i][j] = \u03a3\u2096 A[i][k] \u00d7 B[k][j]"))

        C = A @ B
        lines = []
        for i in range(ra):
            for j in range(cb):
                terms = " + ".join(
                    f"{cls._fmt(A[i,k])}\u00d7{cls._fmt(B[k,j])}"
                    for k in range(ca)
                )
                lines.append(f"C[{i+1},{j+1}] = {terms} = {cls._fmt(C[i,j])}")
        steps.append(cls._step("calc", "\n".join(lines)))

        steps.append(cls._step("title", "Step 3 \u2014 Result"))
        steps.append(cls._step("result", cls._matrix_str(C)))
        return C, steps

    # ── Transpose ─────────────────────────────────────────────────────
    @classmethod
    def transpose(cls, A: np.ndarray):
        steps: List[Dict[str, str]] = []
        r, c = A.shape
        steps.append(cls._step("title", "Step 1 \u2014 Original matrix"))
        steps.append(cls._step("matrix", cls._matrix_str(A)))
        steps.append(cls._step("text",
            f"Original is {r}\u00d7{c}.  Transposed will be {c}\u00d7{r}."))

        steps.append(cls._step("title", "Step 2 \u2014 Swap rows and columns"))
        steps.append(cls._step("text", "A\u1d40[i][j] = A[j][i]"))

        T = A.T.copy()
        lines = []
        for i in range(c):
            for j in range(r):
                lines.append(
                    f"A\u1d40[{i+1},{j+1}] = A[{j+1},{i+1}] = {cls._fmt(T[i,j])}"
                )
        steps.append(cls._step("calc", "\n".join(lines)))

        steps.append(cls._step("title", "Step 3 \u2014 Result"))
        steps.append(cls._step("result", cls._matrix_str(T)))
        return T, steps

    # ── Rank ──────────────────────────────────────────────────────────
    @classmethod
    def rank(cls, A: np.ndarray):
        steps: List[Dict[str, str]] = []
        steps.append(cls._step("title", "Step 1 \u2014 Original matrix"))
        steps.append(cls._step("matrix", cls._matrix_str(A)))

        steps.append(cls._step("title", "Step 2 \u2014 Row reduce"))
        steps.append(cls._step("text",
            "The rank is determined by converting the matrix to row-echelon form. "
            "The number of non-zero rows remaining represents the maximum number "
            "of linearly independent rows or columns."))

        r = int(np.linalg.matrix_rank(A))
        steps.append(cls._step("title", "Step 3 \u2014 Result"))
        steps.append(cls._step("result", f"rank(A) = {r}"))
        return r, steps

    # ── Determinant ───────────────────────────────────────────────────
    @classmethod
    def determinant(cls, A: np.ndarray):
        steps: List[Dict[str, str]] = []
        r, c = A.shape

        steps.append(cls._step("title", "Step 1 \u2014 Verify square"))
        err = cls._require_square(A, "Determinant")
        if err:
            steps.append(err)
            return None, steps
        steps.append(cls._step("text", f"Matrix is {r}\u00d7{c} (square) \u2713"))

        steps.append(cls._step("title", "Step 2 \u2014 Compute determinant"))

        if r == 1:
            d = float(A[0, 0])
            steps.append(cls._step("text", "For a 1\u00d71 matrix, the determinant is the value of the single element itself."))
            steps.append(cls._step("calc", f"det = {cls._fmt(d)}"))

        elif r == 2:
            a, b, cc, dd = A[0,0], A[0,1], A[1,0], A[1,1]
            d = float(a * dd - b * cc)
            steps.append(cls._step("text", "For 2\u00d72:  det = a\u00b7d \u2212 b\u00b7c"))
            steps.append(cls._step("calc",
                f"det = {cls._fmt(a)}\u00b7{cls._fmt(dd)} \u2212 {cls._fmt(b)}\u00b7{cls._fmt(cc)}\n"
                f"    = {cls._fmt(a*dd)} \u2212 {cls._fmt(b*cc)}\n"
                f"    = {cls._fmt(d)}"))

        elif r == 3:
            steps.append(cls._step("text",
                "For 3\u00d73:  Cofactor expansion along row 1."))
            d = float(np.linalg.det(A))
            lines = []
            for j in range(3):
                sign_int = (-1) ** j
                sign_str = "+" if sign_int == 1 else "\u2212"
                minor = np.delete(np.delete(A, 0, axis=0), j, axis=1)
                mdet  = float(np.linalg.det(minor))
                contrib = sign_int * float(A[0, j]) * mdet
                lines.append(
                    f"{sign_str} {cls._fmt(A[0,j])} \u00d7 det(M\u2080{j+1})"
                    f" = {sign_str} {cls._fmt(A[0,j])} \u00d7 {cls._fmt(mdet)}"
                    f" = {cls._fmt(contrib)}"
                )
            lines.append(f"\ndet(A) = {cls._fmt(d)}")
            steps.append(cls._step("calc", "\n".join(lines)))

        else:
            d = float(np.linalg.det(A))
            steps.append(cls._step("text",
                f"For {r}\u00d7{r}: LU decomposition is used for faster computation."))
            steps.append(cls._step("calc", f"det(A) = {cls._fmt(d)}"))

        steps.append(cls._step("title", "Step 3 \u2014 Result"))
        steps.append(cls._step("result", f"det(A) = {cls._fmt(d)}"))
        return d, steps

    # ── Minor Matrix ──────────────────────────────────────────────────
    @classmethod
    def minor_matrix(cls, A: np.ndarray):
        steps: List[Dict[str, str]] = []
        r, c = A.shape

        steps.append(cls._step("title", "Step 1 \u2014 Verify restrictions"))
        err = cls._require_square(A, "Minor matrix")
        if err:
            steps.append(err)
            return None, steps
            
        err_size = cls._require_min_2x2(A, "Minor matrix")
        if err_size:
            steps.append(err_size)
            return None, steps
            
        steps.append(cls._step("text", f"Matrix is {r}\u00d7{c} (square \u2265 2\u00d72) \u2713"))

        steps.append(cls._step("title", "Step 2 \u2014 Compute minors"))
        steps.append(cls._step("text",
            "M[i][j] = determinant of the sub-matrix with row i and column j removed."))

        M = np.zeros((r, c))
        lines = []
        for i in range(r):
            for j in range(c):
                sub = np.delete(np.delete(A, i, axis=0), j, axis=1)
                d   = float(np.linalg.det(sub))
                M[i, j] = d
                lines.append(f"M[{i+1},{j+1}] = {cls._fmt(d)}")
        steps.append(cls._step("calc", "\n".join(lines)))

        steps.append(cls._step("title", "Step 3 \u2014 Minor Matrix"))
        steps.append(cls._step("result", cls._matrix_str(M)))
        return M, steps

    # ── Cofactor Matrix ───────────────────────────────────────────────
    @classmethod
    def cofactor_matrix(cls, A: np.ndarray):
        steps: List[Dict[str, str]] = []
        r, c = A.shape

        steps.append(cls._step("title", "Step 1 \u2014 Verify restrictions"))
        err = cls._require_square(A, "Cofactor matrix")
        if err:
            steps.append(err)
            return None, steps
            
        err_size = cls._require_min_2x2(A, "Cofactor matrix")
        if err_size:
            steps.append(err_size)
            return None, steps
            
        steps.append(cls._step("text", f"Matrix is {r}\u00d7{c} (square \u2265 2\u00d72) \u2713"))

        steps.append(cls._step("title", "Step 2 \u2014 Compute cofactors"))
        steps.append(cls._step("text", "C[i][j] = (\u22121)^(i+j) \u00d7 M[i][j]"))

        CF = np.zeros((r, c))
        lines = []
        for i in range(r):
            for j in range(c):
                sub  = np.delete(np.delete(A, i, axis=0), j, axis=1)
                mval = float(np.linalg.det(sub))
                sign = (-1) ** (i + j)
                cof  = sign * mval
                CF[i, j] = cof
                s_str = "+" if sign == 1 else "\u2212"
                lines.append(
                    f"C[{i+1},{j+1}] = ({s_str}1) \u00d7 {cls._fmt(mval)} = {cls._fmt(cof)}"
                )
        steps.append(cls._step("calc", "\n".join(lines)))

        steps.append(cls._step("title", "Step 3 \u2014 Cofactor Matrix"))
        steps.append(cls._step("result", cls._matrix_str(CF)))
        return CF, steps

    # ── Inverse ───────────────────────────────────────────────────────
    @classmethod
    def inverse(cls, A: np.ndarray):
        steps: List[Dict[str, str]] = []
        r, c = A.shape

        steps.append(cls._step("title", "Step 1 \u2014 Verify square"))
        err = cls._require_square(A, "Inverse")
        if err:
            steps.append(err)
            return None, steps
        steps.append(cls._step("text", f"Matrix is {r}\u00d7{c} (square) \u2713"))

        steps.append(cls._step("title", "Step 2 \u2014 Compute determinant"))
        d = float(np.linalg.det(A))
        steps.append(cls._step("calc", f"det(A) = {cls._fmt(d)}"))

        if abs(d) < 1e-12:
            steps.append(cls._step("error",
                "This operation is not possible.\n\n"
                "det(A) = 0  \u2192  The matrix is singular (not invertible).\n"
                "A matrix is only invertible when its determinant \u2260 0."))
            return None, steps
        steps.append(cls._step("text",
            f"det(A) = {cls._fmt(d)} \u2260 0  \u2192  Inverse exists \u2713"))

        steps.append(cls._step("title", "Step 3 \u2014 Compute inverse"))
        
        if r == 1:
            steps.append(cls._step("text", "For a 1\u00d71 matrix, the inverse is simply the reciprocal of the single element."))
            steps.append(cls._step("calc", f"A\u207b\u00b9 = [1 / {cls._fmt(A[0,0])}]"))
        else:
            steps.append(cls._step("text", "A\u207b\u00b9 = (1 / det(A)) \u00d7 adj(A)"))
            if r <= 4:
                cof = np.zeros((r, c))
                for i in range(r):
                    for j in range(c):
                        sub = np.delete(np.delete(A, i, axis=0), j, axis=1)
                        cof[i, j] = (-1) ** (i + j) * float(np.linalg.det(sub))
                adj = cof.T
                steps.append(cls._step("text",
                    "Adjugate (transpose of cofactor matrix):"))
                steps.append(cls._step("matrix", cls._matrix_str(adj)))
                steps.append(cls._step("calc",
                    f"A\u207b\u00b9 = (1 / {cls._fmt(d)}) \u00d7 adj(A)"))

        inv = np.linalg.inv(A)
        steps.append(cls._step("title", "Step 4 \u2014 Result"))
        steps.append(cls._step("result", cls._matrix_str(inv)))
        return inv, steps