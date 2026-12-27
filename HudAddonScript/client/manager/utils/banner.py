# -*- coding: utf-8 -*-

INDEX_TO_BANNER_DETAIL = {
    0: {"name": "底", "code": "b", "share": "a"},
    1: {"name": "方框边", "code": "bo", "share": "b"},
    2: {"name": "砖纹", "code": "bri", "share": "c"},
    3: {"name": "圆形", "code": "mc", "share": "d"},
    4: {"name": "苦力怕盾徽", "code": "cre", "share": "e"},
    5: {"name": "头颅盾徽", "code": "sku", "share": "f"},
    6: {"name": "斜十字", "code": "cr", "share": "g"},
    7: {"name": "波纹边", "code": "cbo", "share": "h"},
    8: {"name": "右上三角", "code": "ld", "share": "i"},
    9: {"name": "左上三角", "code": "rud", "share": "j"},
    10: {"name": "右下三角", "code": "lud", "share": "k"},
    11: {"name": "左下三角", "code": "rd", "share": "l"},
    12: {"name": "花朵盾徽", "code": "flo", "share": "m"},
    13: {"name": "自上渐淡", "code": "gra", "share": "n"},
    14: {"name": "自下渐淡", "code": "gru", "share": "o"},
    15: {"name": "上半方形", "code": "hh", "share": "p"},
    16: {"name": "下半方形", "code": "hhb", "share": "q"},
    17: {"name": "右半方形", "code": "vh", "share": "r"},
    18: {"name": "左半方形", "code": "vhr", "share": "s"},
    19: {"name": "Mojang徽标", "code": "moj", "share": "t"},
    20: {"name": "菱形", "code": "mr", "share": "u"},
    21: {"name": "竖条纹", "code": "ss", "share": "v"},
    22: {"name": "右底方", "code": "bl", "share": "w"},
    23: {"name": "左底方", "code": "br", "share": "x"},
    24: {"name": "右顶方", "code": "tl", "share": "y"},
    25: {"name": "左顶方", "code": "tr", "share": "z"},
    26: {"name": "正十字", "code": "sc", "share": "A"},
    27: {"name": "底横条", "code": "bs", "share": "B"},
    28: {"name": "中竖条", "code": "cs", "share": "C"},
    29: {"name": "左斜条", "code": "dls", "share": "D"},
    30: {"name": "右斜条", "code": "drs", "share": "E"},
    31: {"name": "右竖条", "code": "ls", "share": "F"},
    32: {"name": "中横条", "code": "ms", "share": "G"},
    33: {"name": "左竖条", "code": "rs", "share": "H"},
    34: {"name": "顶横条", "code": "ts", "share": "I"},
    35: {"name": "底三角", "code": "bt", "share": "J"},
    36: {"name": "顶三角", "code": "tt", "share": "K"},
    37: {"name": "底波纹", "code": "bts", "share": "L"},
    38: {"name": "顶波纹", "code": "tts", "share": "M"},
    39: {"name": "猪鼻", "code": "pig", "share": "N"},
    40: {"name": "地球盾徽", "code": "glb", "share": "O"}
    }
CODE_TO_INDEX = dict(((p["code"], i) for (i, p) in INDEX_TO_BANNER_DETAIL.iteritems()))

def ItemToBaner(item):
    if item:
        banner = [{"color": item["newAuxValue"], "pattern": 0}]
        if "userData" in item and item["userData"] and "Patterns" in item["userData"] and item["userData"]["Patterns"]:
            for p in item["userData"]["Patterns"]:
                color = p["Color"]["__value__"]
                code = p["Pattern"]["__value__"]
                banner.append({"color": color, "pattern": CODE_TO_INDEX.get(code, 1)})
        return banner


def get_banner_pattern(item):
    if item and item["newItemName"] == "minecraft:banner" and "userData" in item and item["userData"] and "Patterns" in item["userData"] and item["userData"]["Patterns"]:
        banner = "0_"
        for p in item["userData"]["Patterns"]:
            banner += str(CODE_TO_INDEX.get(p["Pattern"]["__value__"], 1)) + "_"
        return banner
    return ""


def get_banner_color(item):
    if item and item["newItemName"] == "minecraft:banner" and "userData" in item and item["userData"] and "Patterns" in item["userData"] and item["userData"]["Patterns"]:
        banner = str(item["newAuxValue"]) + "_"
        for p in item["userData"]["Patterns"]:
            banner += str(p["Color"]["__value__"]) + "_"
        return banner
    return ""


def get_banner_type(item):
    if item and item["newItemName"] == "minecraft:banner" and "userData" in item and item["userData"] and "Type" in item["userData"]:
        return item["userData"]["Type"]["__value__"]
    return 0
