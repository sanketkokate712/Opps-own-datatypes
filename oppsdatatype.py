from typing import Iterable, List, Sequence, Tuple
import math


def _is_number(x):
	return isinstance(x, (int, float))


class Vector:
	"""Simple fixed-length numeric vector."""

	def __init__(self, data: Iterable):
		self._data = [float(x) for x in data]

	def __len__(self) -> int:
		return len(self._data)

	def __getitem__(self, i):
		return self._data[i]

	def __iter__(self):
		return iter(self._data)

	def to_list(self) -> List[float]:
		return list(self._data)

	def __repr__(self):
		return f"Vector({self._data})"

	def __str__(self):
		return "[" + ", ".join(str(x) for x in self._data) + "]"

	def _check_other(self, other):
		if not isinstance(other, Vector) or len(other) != len(self):
			raise ValueError("Operand must be a Vector of same length")

	def __add__(self, other):
		self._check_other(other)
		return Vector(a + b for a, b in zip(self._data, other._data))

	def __sub__(self, other):
		self._check_other(other)
		return Vector(a - b for a, b in zip(self._data, other._data))

	def __mul__(self, scalar):
		if not _is_number(scalar):
			return NotImplemented
		return Vector(x * scalar for x in self._data)

	def __rmul__(self, scalar):
		return self.__mul__(scalar)

	def dot(self, other) -> float:
		self._check_other(other)
		return sum(a * b for a, b in zip(self._data, other._data))

	def norm(self) -> float:
		return math.sqrt(sum(x * x for x in self._data))


class Matrix:
	"""Simple dense matrix.

	Rows should be a sequence of sequences (rows). All rows must have equal length.
	"""

	def __init__(self, rows: Sequence[Sequence]):
		if not rows:
			raise ValueError("Matrix must have at least one row")
		self._rows: List[List[float]] = [list(map(float, r)) for r in rows]
		row_lengths = {len(r) for r in self._rows}
		if len(row_lengths) != 1:
			raise ValueError("All matrix rows must have the same length")
		self._n = len(self._rows)
		self._m = len(self._rows[0])

	@property
	def shape(self) -> Tuple[int, int]:
		return (self._n, self._m)

	def __repr__(self):
		return f"Matrix({self._rows})"

	def __str__(self):
		return "\n".join("[" + ", ".join(str(x) for x in r) + "]" for r in self._rows)

	def __add__(self, other):
		if not isinstance(other, Matrix) or other.shape != self.shape:
			raise ValueError("Both operands must be Matrices of the same shape")
		rows = [[a + b for a, b in zip(r1, r2)] for r1, r2 in zip(self._rows, other._rows)]
		return Matrix(rows)

	def __sub__(self, other):
		if not isinstance(other, Matrix) or other.shape != self.shape:
			raise ValueError("Both operands must be Matrices of the same shape")
		rows = [[a - b for a, b in zip(r1, r2)] for r1, r2 in zip(self._rows, other._rows)]
		return Matrix(rows)

	def __mul__(self, other):
		# scalar multiplication
		if _is_number(other):
			return Matrix([[x * other for x in r] for r in self._rows])
		return NotImplemented

	def __rmul__(self, other):
		return self.__mul__(other)

	def transpose(self):
		cols = list(zip(*self._rows))
		return Matrix([list(c) for c in cols])

	def __matmul__(self, other):
		# Matrix @ Matrix or Matrix @ Vector
		if isinstance(other, Matrix):
			a_n, a_m = self.shape
			b_n, b_m = other.shape
			if a_m != b_n:
				raise ValueError("Incompatible matrix shapes for multiplication")
			result = [[sum(self._rows[i][k] * other._rows[k][j] for k in range(a_m))
					   for j in range(b_m)] for i in range(a_n)]
			return Matrix(result)
		if isinstance(other, Vector):
			a_n, a_m = self.shape
			if a_m != len(other):
				raise ValueError("Matrix columns must equal vector length")
			res = [sum(self._rows[i][k] * other[k] for k in range(a_m)) for i in range(a_n)]
			return Vector(res)
		return NotImplemented

	def to_list(self) -> List[List[float]]:
		return [list(r) for r in self._rows]


if __name__ == "__main__":
	# quick demonstration tests
	print("Vector tests:")
	v1 = Vector([1, 2, 3])
	v2 = Vector([4, 5, 6])
	print("v1:", v1)
	print("v2:", v2)
	print("v1 + v2:", v1 + v2)
	print("v1 - v2:", v1 - v2)
	print("2 * v1:", 2 * v1)
	print("v1 dot v2:", v1.dot(v2))
	print("norm(v1):", v1.norm())

	print("\nMatrix tests:")
	A = Matrix([[1, 2], [3, 4]])
	B = Matrix([[5, 6], [7, 8]])
	print("A:\n", A)
	print("B:\n", B)
	print("A + B:\n", A + B)
	print("A - B:\n", A - B)
	print("2 * A:\n", 2 * A)
	print("A @ B:\n", A @ B)
	print("A.T:\n", A.transpose())
	v = Vector([1, 0])
	print("A @ v:", A @ v)

