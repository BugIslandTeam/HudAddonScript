# -*- coding: utf-8 -*-

from .event import *
from .listen import Listen, EventPriority

def dealunicode(_instance):
    if isinstance(_instance, unicode):
        return _instance.encode("utf8")
    if isinstance(_instance, list):
        result = []
        for value in _instance:
            result.append(dealunicode(value))
        return result
    if isinstance(_instance, dict):
        result = {}
        for (key, value) in _instance.items():
            result[dealunicode(key)] = dealunicode(value)
        return result
    if isinstance(_instance, tuple):
        return tuple((dealunicode(d) for d in _instance))
    if isinstance(_instance, set):
        return set((dealunicode(d) for d in _instance))
    return _instance
