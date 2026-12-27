# -*- coding: utf-8 -*-

class ClassPathMixin:
    @classmethod
    def cls_path(cls):
        return cls.__module__ + "." + cls.__name__
