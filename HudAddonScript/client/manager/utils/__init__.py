# -*- coding: utf-8 -*-

import re
import mod.client.extraClientApi as clientApi

compFactory = clientApi.GetEngineCompFactory()
ItemComp = compFactory.CreateItem(clientApi.GetLevelId())
item_info_cache = {}
def GetItemInfo(item):
    """
    对分解物进行缓存
    """
    name = item["newItemName"] if "newItemName" in item else item["item"]
    aux = item.get("newAuxValue", 0)
    ench = False
    if ("enchantData" in item and item["enchantData"]) or ("modEnchantData" in item and item["modEnchantData"]):
        ench = True
    elif "userData" in item and item["userData"] and "ench" in item["userData"] and item["userData"]["ench"]:
        ench = True
    key = (name, aux, ench)
    if key not in item_info_cache:
        info = ItemComp.GetItemBasicInfo(name, auxValue=aux, isEnchanted=ench)
        if info:
            item_info_cache[key] = info
        else:
            return info
    return item_info_cache[key]


def GetItemInfoByName(itemName, auxValue=0):
    key = (itemName, auxValue, False)
    if key in item_info_cache:
        return item_info_cache[key]
    info = ItemComp.GetItemBasicInfo(itemName, auxValue, isEnchanted=False)
    item_info_cache[key] = info
    return info


def GetItemMaxStack(itemName, auxValue):
    info = GetItemInfoByName(itemName, auxValue)
    return info["maxStackSize"]


def GetItemMaxDurability(itemName, auxValue):
    info = GetItemInfoByName(itemName, auxValue)
    return info["maxDurability"]


def GetItemIdAux(itemName, auxValue=0):
    info = GetItemInfoByName(itemName, auxValue)
    if info:
        return info["id_aux"]
    return 0


def issameitmedictignorecount(old, new):
    if old["newAuxValue"] == new["newAuxValue"] and old["newItemName"] == new["newItemName"]:
        old_userData = old["userData"] if "userData" in old else None
        new_userData = new["userData"] if "userData" in new else None
        return old_userData == new_userData
    return False


item_hover_cache = {}
EMOTICONS = {
    "touch_fly_up": "",
    "light_mouse_middle_button": "",
    "mouse_left_button": "",
    "rift_left_grab": "",
    "rift_A": "",
    "tip_touch_sneak": "",
    "xbox_bumper_right": "",
    "tip_face_button_right": "",
    "ps4_face_button_down": "",
    "ps4_trigger_right": "",
    "light_mouse_left_button": "",
    "xbox_stick_left": "",
    "rift_0": "",
    "touch_fly_down": "",
    "xbox_bumper_left": "",
    "ps4_bumper_right": "",
    "ps4_bumper_left": "",
    "ps4_trigger_left": "",
    "switch_face_button_right": "",
    "mouse_middle_button": "",
    "rift_X": "",
    "rift_Y": "",
    "xbox_stick_right": "",
    "craftable_toggle_off": "",
    "rift_B": "",
    "switch_select": "",
    "switch_dpad_down": "",
    "ps4_select": "",
    "xbox_trigger_right": "",
    "windowsmr_right_touchpad": "",
    "windowsmr_left_touchpad": "",
    "rift_right_trigger": "",
    "windowsmr_menu": "",
    "tip_touch_fly_up": "",
    "tip_face_button_left": "",
    "token": "",
    "tip_right_trigger": "",
    "rift_right_grab": "",
    "switch_dpad_up": "",
    "nbsp": "",
    "switch_face_button_up": "",
    "xbox_face_button_up": "",
    "switch_trigger_right": "",
    "armor": "",
    "xbox_select": "",
    "tip_left_stick": "",
    "rift_right_stick": "",
    "tip_touch_forward": "",
    "switch_start": "",
    "tip_touch_left": "",
    "ps4_face_button_right": "",
    "switch_stick_right": "",
    "ps4_dpad_left": "",
    "immersive_reader_button": "",
    "xbox_dpad_right": "",
    "ps4_start": "",
    "mouse_right_button": "",
    "xbox_dpad_down": "",
    "xbox_dpad_up": "",
    "switch_trigger_left": "",
    "touch_sneak": "",
    "tip_face_button_up": "",
    "ps4_face_button_left": "",
    "ps4_dpad_up": "",
    "windowsmr_right_grab": "",
    "xbox_start": "",
    "switch_bumper_right": "",
    "tip_touch_jump": "",
    "light_mouse_right_button": "",
    "windowsmr_right_trigger": "",
    "touch_right": "",
    "switch_face_button_down": "",
    "xbox_face_button_left": "",
    "xbox_face_button_right": "",
    "tip_touch_right": "",
    "solid_star": "",
    "mouse_button": "",
    "xbox_face_button_down": "",
    "xbox_trigger_left": "",
    "windowsmr_left_trigger": "",
    "shank": "",
    "rift_left_stick": "",
    "windowsmr_left_stick": "",
    "windowsmr_right_stick": "",
    "touch_left": "",
    "windowsmr_right_touchpad_horizontal": "",
    "windowsmr_windows": "",
    "tip_face_button_down": "",
    "windowsmr_left_grab": "",
    "tip_touch_back": "",
    "tip_right_stick": "",
    "ps4_face_button_up": "",
    "switch_stick_left": "",
    "tip_touch_fly_down": "",
    "touch_back": "",
    "rift_left_trigger": "",
    "minecoin": "",
    "hollow_star": "",
    "tip_left_trigger": "",
    "ps4_dpad_down": "",
    "touch_forward": "",
    "windowsmr_left_touchpad_vertical": "",
    "windowsmr_left_touchpad_horizontal": "",
    "windowsmr_right_touchpad_vertical": "",
    "ps4_dpad_right": "",
    "code_builder_button": "",
    "ps4_stick_right": "",
    "craftable_toggle_on": "",
    "switch_dpad_right": "",
    "light_mouse_button": "",
    "switch_dpad_left": "",
    "tip_touch_inventory": "",
    "switch_face_button_left": "",
    "switch_bumper_left": "",
    "xbox_dpad_left": "",
    "touch_jump": "",
    "ps4_stick_left": ""
    }

emoticon_pattern = re.compile(":([a-z_].*?):")
def compile_line(line):
    match = emoticon_pattern.finditer(line)
    emoticons = []
    for result in match:
        group = result.group(1)
        start = result.start()
        end = result.end()
        if group in EMOTICONS:
            emoticons.append((group, start, end))
    offset = 0
    for (group, start, end) in emoticons:
        this = EMOTICONS[group]
        line = line[:start + offset] + this + line[end + offset:]
        offset += (len(this) - end) + start
    return line


def get_hover_text(item, showCategory=False):
    """
    返回物品基础文本信息
    """
    if item:
        name = item["newItemName"]
        aux = item.get("newAuxValue", 0)
        userData = item.get("userData")
        key = None
        if not userData:
            key = (name, aux, showCategory)
            if key in item_hover_cache:
                return item_hover_cache[key]
        hoverText = ItemComp.GetItemFormattedHoverText(name, aux, showCategory=showCategory, userData=userData)
        hoverText = compile_line(hoverText)
        if key:
            item_hover_cache[key] = hoverText
        return hoverText
    return ""


def get_item_item_id_aux(item):
    """
    返回物品基础信息中的id_aux值，用于物品控件显示
    """
    if item:
        info = GetItemInfo(item)
        if info:
            return info["id_aux"]
    return 0


def get_stack_count(item):
    if item and "count" in item:
        count = item["count"]
        if count > 1:
            return str(count)
    return ""


def get_durability_total_amount(item):
    if item:
        if "userData" in item and item["userData"] and "ModMaxDamage" in item["userData"]:
            maxdurability = item["userData"]["ModMaxDamage"]["__value__"]
        else:
            info = GetItemInfo(item)
            if info:
                maxdurability = info["maxDurability"]
            else:
                maxdurability = 0
        return maxdurability
    return 0


def get_durability_current_amount(item):
    if item:
        if "durability" in item:
            return item["durability"]
        maxdurability = get_durability_total_amount(item)
        if "userData" in item and item["userData"] and "Damage" in item["userData"]:
            used = item["userData"]["Damage"]["__value__"]
            return maxdurability - used
        return maxdurability
    return 0


def get_durability_visible(item):
    if item:
        total = get_durability_total_amount(item)
        current = get_durability_current_amount(item)
        if 0 < current < total:
            return True
    return False


def is_item_locked(item):
    """
    0 没有
    1 完全锁定
    2 锁死在inventory
    """
    if item and "userData" in item and item["userData"] and "minecraft:item_lock" in item["userData"]:
        return item["userData"]["minecraft:item_lock"]["__value__"]
    return 0


def get_item_custom_color(item):
    if item and "userData" in item and item["userData"] and "customColor" in item["userData"]:
        return item["userData"]["customColor"]["__value__"]
    return 0
