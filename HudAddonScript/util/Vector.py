# -*- coding: utf-8 -*-

import math

class Vector(object):
    @classmethod
    def add(cls, a, b):
        return cls(*a) + cls(*b)

    @classmethod
    def sub(cls, a, b):
        return cls(*a) - cls(*b)

    @classmethod
    def mul(cls, a, b):
        return cls(*a) * cls(*b)

    @classmethod
    def div(cls, a, b):
        return cls(*a) / cls(*b)

    @classmethod
    def dot(cls, left, right):
        return sum(cls.mul(left, right))

    @classmethod
    def norm_dot(cls, left, right):
        left = cls(*left).normalized()
        right = cls(*right).normalized()
        return sum(cls.mul(left, right))

    def normalized(self):
        pass


class Vector2(Vector):
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __add__(self, other):
        """
        :type other: Vector2
        :rtype: Vector2
        """
        return Vector2(self.x + other.x, self.y + other.y)

    def __sub__(self, other):
        """
        :type other: Vector2
        :rtype: Vector2
        """
        return Vector2(self.x - other.x, self.y - other.y)

    def __mul__(self, other):
        if isinstance(other, Vector2):
            return Vector2(self.x * other.x, self.y * other.y)
        return Vector2(self.x * other, self.y * other)

    def __div__(self, other):
        if isinstance(other, Vector2):
            return Vector2(self.x / float(other.x), self.y / float(other.y))
        return Vector2(self.x / float(other), self.y / float(other))

    def length(self):
        total = math.pow(self.x, 2) + math.pow(self.y, 2)
        return math.sqrt(total)

    def normalized(self):
        divisor = self.length()
        if divisor != 0:
            return Vector2(self.x / float(divisor), self.y / float(divisor))
        return Vector2(0, 0)

    @classmethod
    def cross(cls, v1, v2):
        return Vector2(v1.x * v2.y, v2.x * v1.y)


class Vector3(Vector):
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z

    def __add__(self, other):
        """
        :type other: Vector3
        :rtype: Vector3
        """
        return Vector3(self.x + other.x, self.y + other.y, self.z + other.z)

    def __sub__(self, other):
        return Vector3(self.x - other.x, self.y - other.y, self.z - other.z)

    def __mul__(self, other):
        if isinstance(other, Vector3):
            return Vector3(self.x * other.x, self.y * other.y, self.z * other.z)
        return Vector3(self.x * other, self.y * other, self.z * other)

    def __div__(self, other):
        if isinstance(other, Vector3):
            return Vector3(self.x / float(other.x), self.y / float(other.y), self.z / float(other.z))
        return Vector3(self.x / float(other), self.y / float(other), self.z / float(other))

    def length(self):
        total = math.pow(self.x, 2) + math.pow(self.y, 2) + math.pow(self.z, 2)
        return math.sqrt(total)

    def normalized(self):
        divisor = self.length()
        if divisor != 0:
            return Vector3(self.x / float(divisor), self.y / float(divisor), self.z / float(divisor))
        return Vector3(0, 0, 0)

    @classmethod
    def cross(cls, v1, v2):
        return Vector3((v1.y * v2.z) - (v1.z * v2.y), (v1.z * v2.x) - (v1.x * v2.z), (v1.x * v2.y) - (v1.y * v2.x))
