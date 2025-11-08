import math


class Fraction:
    def __init__(self, n, d):
        if d == 0:
            raise ValueError("Denominator cannot be zero")
        # store as integers
        self.num = int(n)
        self.den = int(d)
        self._normalize()

    def __str__(self):
        return "{}/{}".format(self.num, self.den)

    def __repr__(self):
        return f"Fraction({self.num}, {self.den})"

    def __add__(self, other):
        if not isinstance(other, Fraction):
            return NotImplemented
        temp_num = self.num * other.den + other.num * self.den
        temp_den = self.den * other.den
        return Fraction(temp_num, temp_den)

    def _normalize(self):
        # Ensure denominator positive and fraction reduced
        if self.den < 0:
            self.num = -self.num
            self.den = -self.den
        g = math.gcd(self.num, self.den)
        if g != 0:
            self.num //= g
            self.den //= g


if __name__ == "__main__":
    # quick self-test
    a = Fraction(1, 2)
    b = Fraction(3, 4)
    print(a, "+", b, "=", a + b)