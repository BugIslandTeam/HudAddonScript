# -*- coding: utf-8 -*-

import traceback
from copy import deepcopy
from functools import wraps
from math import floor
from random import random
from mod_log import logger

class Singleton(type):
    _instances = {}
    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super(Singleton, cls).__call__(*args, **kwargs)
        return cls._instances[cls]


def get_time_counter(seconds):
    seconds = int(seconds)
    if seconds >= 0:
        return "{:0>2d}:{:0>2d}".format(seconds / 60, seconds % 60)
    return "00:00"


def unicode_escape(unicode_text):
    return unicode_text.decode("unicode_escape").encode("utf8")


def catch(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            r = func(*args, **kwargs)
            return r
        except Exception, e:
            logger.error(str(e))
            traceback.print_exc()

    return wrapper


def decode_unicode(data):
    if isinstance(data, unicode):
        return data.encode("utf8")
    if isinstance(data, (list, tuple, set, frozenset)):
        return type(data)((decode_unicode(v) for v in data))
    if isinstance(data, dict):
        return type(data)(((decode_unicode(k), decode_unicode(v)) for (k, v) in data.iteritems()))
    return data


def update_dict(old, new):
    """
    更新dict，把new更新到old里
    """
    for key in new:
        if key in old and isinstance(old[key], dict):
            if isinstance(new[key], dict):
                update_dict(old[key], new[key])
                continue
        else:
            old[key] = deepcopy(new[key])
    return old


def filling_dict(config, default):
    """
    根据default对config查漏补缺
    """
    for key in default:
        if key not in config:
            config[key] = deepcopy(default[key])
            continue
        if isinstance(config[key], dict) and isinstance(default[key], dict):
            filling_dict(config[key], default[key])
    return config


def get_float_color(r, g, b):
    return (r / 255.0, g / 255.0, b / 255.0, 1.0)


def get_gradient_color(start_color, end_color, progress):
    if start_color == end_color:
        return start_color
    return tuple((int(d[0] + ((d[1] - d[0]) * progress)) for d in zip(start_color, end_color)))


def int_to_roman(num):
    num = int(num)
    values = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1]
    numerals = ["M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"]
    (res, i) = ("", 0)
    while num:
        res += (num / values[i]) * numerals[i]
        num %= values[i]
        i += 1
    return res


def random_float_to_int(num):
    numInt = int(num)
    left = num - numInt
    if left > 0 and random() < left:
        numInt += 1
    return numInt


def get_block_pos(pos):
    return (int(floor(pos[0])), int(floor(pos[1])), int(floor(pos[2])))


def reformat_item(item):
    if item:
        result = {"newItemName": item["newItemName"], "newAuxValue": item["newAuxValue"], "count": item["count"]}
        if "userData" in item:
            if item["userData"]:
                result["userData"] = deepcopy(item["userData"])
        else:
            if "modEnchantData" in item:
                result["modEnchantData"] = deepcopy(item["modEnchantData"])
            if "enchantData" in item:
                result["enchantData"] = deepcopy(item["enchantData"])
            if "durability" in item:
                result["durability"] = item["durability"]
            if "customTips" in item:
                result["customTips"] = item["customTips"]
            if "extraId" in item:
                result["extraId"] = item["extraId"]
            if "showInHand" in item:
                result["showInHand"] = item["showInHand"]
        return result
    return item


class CompFactory(object):
    def __init__(self, instance):
        self._instance = instance
        self.__comp_cache = {}

    def _on_remove_entity_binding(self, event):
        entityId = event["id"]
        if entityId in self.__comp_cache:
            self.__comp_cache.pop(entityId)

    def _func_wrapper(self, name, func):
        @wraps(func)
        def wrapper(entityId):
            if entityId not in self.__comp_cache:
                self.__comp_cache[entityId] = {}
            if name in self.__comp_cache[entityId]:
                return self.__comp_cache[entityId][name]
            result = func(entityId)
            self.__comp_cache[entityId][name] = result
            return result

        return wrapper

    def __getattr__(self, item):
        value = getattr(self._instance, item, None)
        if callable(value):
            value = self._func_wrapper(item, value)
        setattr(self, item, value)
        return value
