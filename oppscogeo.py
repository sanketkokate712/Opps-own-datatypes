"""Coordinate geometry utilities and simple data types.

Provides lightweight Point/Vector, Line, Segment, Circle and Polygon
implementations with common operations: distance, dot/cross, projection,
intersections, area, containment, and some small helpers.

This is intended for learning and small scripts. For heavy numeric work
use numpy/shapely.
"""

from __future__ import annotations
from typing import List, Tuple, Optional
import math


EPS = 1e-9


class Point:
	"""2D point / vector with common vector operations."""

	__slots__ = ("x", "y")

	def __init__(self, x: float = 0.0, y: float = 0.0):
		self.x = float(x)
		self.y = float(y)

	def __repr__(self) -> str:
		return f"Point({self.x}, {self.y})"

	def __str__(self) -> str:
		return f"({self.x}, {self.y})"

	def __add__(self, other: "Point") -> "Point":
		return Point(self.x + other.x, self.y + other.y)

	def __sub__(self, other: "Point") -> "Point":
		return Point(self.x - other.x, self.y - other.y)

	def __mul__(self, k: float) -> "Point":
		return Point(self.x * k, self.y * k)

	def __rmul__(self, k: float) -> "Point":
		return self.__mul__(k)

	def __truediv__(self, k: float) -> "Point":
		return Point(self.x / k, self.y / k)

	def dot(self, other: "Point") -> float:
		return self.x * other.x + self.y * other.y

	def cross(self, other: "Point") -> float:
		return self.x * other.y - self.y * other.x

	def norm2(self) -> float:
		return self.x * self.x + self.y * self.y

	def norm(self) -> float:
		return math.hypot(self.x, self.y)

	def distance_to(self, other: "Point") -> float:
		return (self - other).norm()

	def rotate(self, angle_rad: float) -> "Point":
		c = math.cos(angle_rad)
		s = math.sin(angle_rad)
		return Point(self.x * c - self.y * s, self.x * s + self.y * c)

	def project_onto(self, other: "Point") -> "Point":
		"""Return projection of this vector onto `other` (other treated as vector).
		If other is zero vector, returns origin Point(0,0).
		"""
		denom = other.norm2()
		if denom < EPS:
			return Point(0.0, 0.0)
		factor = self.dot(other) / denom
		return other * factor


class Line:
	"""Infinite line through points p and q.

	Represented as parametric p + t*(q-p). If p==q it's a degenerate line.
	"""

	def __init__(self, p: Point, q: Point):
		self.p = p
		self.q = q

	def direction(self) -> Point:
		return self.q - self.p

	def distance_to_point(self, r: Point) -> float:
		# distance from r to line
		d = self.direction()
		area = abs((r - self.p).cross(d))
		return area / (d.norm() + EPS)

	def intersection(self, other: "Line") -> Optional[Point]:
		# Solve p + t*(r) = q + u*(s)
		r = self.direction()
		s = other.direction()
		denom = r.cross(s)
		if abs(denom) < EPS:
			return None
		t = (other.p - self.p).cross(s) / denom
		return self.p + r * t


class Segment:
	"""Closed segment between endpoints a and b."""

	def __init__(self, a: Point, b: Point):
		self.a = a
		self.b = b

	def bbox(self) -> Tuple[float, float, float, float]:
		return (min(self.a.x, self.b.x), max(self.a.x, self.b.x), min(self.a.y, self.b.y), max(self.a.y, self.b.y))

	def contains_point(self, p: Point) -> bool:
		ap = p - self.a
		ab = self.b - self.a
		if abs(ap.cross(ab)) > EPS:
			return False
		dot = ap.dot(ab)
		return -EPS <= dot <= ab.dot(ab) + EPS

	def intersects(self, other: "Segment") -> bool:
		# segment intersection via orientation tests
		def orient(a, b, c):
			return (b - a).cross(c - a)

		o1 = orient(self.a, self.b, other.a)
		o2 = orient(self.a, self.b, other.b)
		o3 = orient(other.a, other.b, self.a)
		o4 = orient(other.a, other.b, self.b)

		if o1 * o2 < -EPS and o3 * o4 < -EPS:
			return True

		# collinear cases
		if abs(o1) < EPS and self.contains_point(other.a):
			return True
		if abs(o2) < EPS and self.contains_point(other.b):
			return True
		if abs(o3) < EPS and other.contains_point(self.a):
			return True
		if abs(o4) < EPS and other.contains_point(self.b):
			return True
		return False

	def intersection_point(self, other: "Segment") -> Optional[Point]:
		L1 = Line(self.a, self.b)
		L2 = Line(other.a, other.b)
		ip = L1.intersection(L2)
		if ip is None:
			return None
		if self.contains_point(ip) and other.contains_point(ip):
			return ip
		return None


class Circle:
	def __init__(self, center: Point, radius: float):
		self.center = center
		self.radius = float(radius)

	def contains(self, p: Point) -> bool:
		return self.center.distance_to(p) <= self.radius + EPS

	def intersects_segment(self, seg: Segment) -> bool:
		# distance from center to line, and check projection lies within seg or endpoints within circle
		L = Line(seg.a, seg.b)
		proj = (self.center - L.p).project_onto(L.direction())
		proj_point = L.p + proj
		if seg.contains_point(proj_point) and self.contains(proj_point):
			return True
		return self.contains(seg.a) or self.contains(seg.b)


class Polygon:
	"""Simple polygon given by list of vertices (in order).

	Methods: area (signed), contains_point (ray casting), centroid (approx).
	"""

	def __init__(self, vertices: List[Point]):
		if len(vertices) < 3:
			raise ValueError("Polygon needs at least 3 vertices")
		self.v = vertices

	def area(self) -> float:
		a = 0.0
		n = len(self.v)
		for i in range(n):
			j = (i + 1) % n
			a += self.v[i].cross(self.v[j])
		return 0.5 * a

	def contains_point(self, p: Point) -> bool:
		# ray casting algorithm (winding number simplified)
		inside = False
		n = len(self.v)
		for i in range(n):
			a = self.v[i]
			b = self.v[(i + 1) % n]
			# check if point is on edge
			seg = Segment(a, b)
			if seg.contains_point(p):
				return True
			# check crossings
			if ((a.y > p.y) != (b.y > p.y)):
				x_at_y = a.x + (b.x - a.x) * (p.y - a.y) / (b.y - a.y)
				if p.x < x_at_y:
					inside = not inside
		return inside

	def centroid(self) -> Point:
		# polygon centroid formula for non-self-intersecting polygon
		A = self.area()
		if abs(A) < EPS:
			raise ValueError("Degenerate polygon with zero area")
		cx = 0.0
		cy = 0.0
		n = len(self.v)
		for i in range(n):
			j = (i + 1) % n
			cross = self.v[i].cross(self.v[j])
			cx += (self.v[i].x + self.v[j].x) * cross
			cy += (self.v[i].y + self.v[j].y) * cross
		cx /= (6.0 * A)
		cy /= (6.0 * A)
		return Point(cx, cy)


if __name__ == "__main__":
	# Demo usage
	print("Point/Vector ops:")
	p = Point(1, 2)
	q = Point(4, 6)
	print("p:", p)
	print("q:", q)
	print("q - p:", q - p)
	print("dot:", p.dot(q))
	print("cross:", p.cross(q))
	print("distance:", p.distance_to(q))

	print("\nLine/Segment intersection:")
	s1 = Segment(Point(0, 0), Point(4, 4))
	s2 = Segment(Point(0, 4), Point(4, 0))
	print("s1 intersects s2:", s1.intersects(s2))
	ip = s1.intersection_point(s2)
	print("intersection point:", ip)

	print("\nCircle tests:")
	c = Circle(Point(0, 0), 2.0)
	print("c contains (1,1):", c.contains(Point(1, 1)))
	print("segment intersects circle:", c.intersects_segment(Segment(Point(-3, 0), Point(3, 0))))

	print("\nPolygon tests:")
	poly = Polygon([Point(0, 0), Point(4, 0), Point(4, 3), Point(0, 3)])
	print("area:", poly.area())
	print("centroid:", poly.centroid())
	print("contains (2,1):", poly.contains_point(Point(2, 1)))
	print("contains (10,10):", poly.contains_point(Point(10, 10)))

