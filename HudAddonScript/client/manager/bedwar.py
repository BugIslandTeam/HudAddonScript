# -*- coding: utf-8 -*-

import re
import mod.client.extraClientApi as clientApi
from HudAddonScript.config.modConfig import ITEM_TO_ID_TABLE
from HudAddonScript.util.common import Singleton

SHOP_LABELS = ("方块", "剑", "护甲", "工具", "弓", "道具", "药水")
TEXTURETABLE = {
    "IRON_INGOT": "textures/items/iron_ingot",
    "GOLD_INGOT": "textures/items/gold_ingot",
    "DIAMOND": "textures/items/diamond",
    "EMERALD": "textures/items/emerald",
    "EXPERIENCE_BOTTLE": "textures/items/experience_bottle"
    }

item_idaux_cache = {}
ItemGetInfo = clientApi.GetEngineCompFactory().CreateItem(clientApi.GetLevelId()).GetItemBasicInfo
class BedwarShopManager(object):
    __metaclass__ = Singleton
    def __init__(self):
        self.selected_index = 0
        self.shop_config = {}
        self.shop_keys = {}
        self.shop_labels = {}
        self.player_currency = {}
        self._cache_shop_len = {}
        self._cache_shop_lore = {}
        self.exp_mode = False

    def add_goods(self, shop_index, price, reward):
        if price[0] == "EXPERIENCE_BOTTLE":
            self.exp_mode = True
        if shop_index not in self.shop_config:
            self.shop_config[shop_index] = {}
        if shop_index not in self._cache_shop_lore:
            self._cache_shop_lore[shop_index] = {}
        index = len(self.shop_config[shop_index])
        self.shop_config[shop_index][index] = {}
        self.shop_config[shop_index][index]["price"] = price
        self.shop_config[shop_index][index]["reward"] = reward
        self._cache_shop_len[shop_index] = index + 1

    def reset_index(self):
        self.selected_index = 0

    def get_shop_label(self, shop_index):
        return self.shop_labels.get(shop_index) or SHOP_LABELS[shop_index]

    def clear(self):
        self.player_currency.clear()
        self.shop_config.clear()
        self.shop_keys.clear()
        self.shop_labels.clear()
        self._cache_shop_len.clear()
        self._cache_shop_lore.clear()
        self.exp_mode = False

    def clear_index(self, shop_index):
        self.shop_config[shop_index] = {}
        self._cache_shop_len[shop_index] = 0
        self._cache_shop_lore[shop_index] = {}

    def set_currency(self, currency, value):
        self.player_currency[currency] = value

    @property
    def iron_num(self):
        return str(self.player_currency.get("IRON_INGOT", 0))

    @property
    def gold_num(self):
        return str(self.player_currency.get("GOLD_INGOT", 0))

    @property
    def diamond_num(self):
        return str(self.player_currency.get("DIAMOND", 0))

    @property
    def emerald_num(self):
        return str(self.player_currency.get("EMERALD", 0))

    @property
    def exp_num(self):
        return str(self.player_currency.get("EXPERIENCE_BOTTLE", 0))

    @property
    def shop_len(self):
        return self._cache_shop_len.get(self.selected_index, 0)

    def get_index_by_index(self, index):
        if self.selected_index in self.shop_config and index in self.shop_config[self.selected_index]:
            return self.shop_config[self.selected_index][index]

    def get_can_buy(self, index):
        item = self.get_index_by_index(index)
        if item:
            (currency, need_num) = item["price"]
            if currency in self.player_currency and self.player_currency[currency] >= need_num:
                return True
            return False
        return False

    def get_goods_lore(self, index):
        if index in self._cache_shop_lore[self.selected_index]:
            return self._cache_shop_lore[self.selected_index][index]
        item = self.get_index_by_index(index)
        if item:
            lores = item["reward"]["lore"]
            lores = list(filter(lambda d: not re.search("^(§.)*$", d), lores))
            if lores:
                lore = "\n".join(lores)
            else:
                lore = ""
            self._cache_shop_lore[self.selected_index][index] = lore
            return lore
        return ""

    def get_item_need_num(self, index):
        item = self.get_index_by_index(index)
        if item:
            price = item["price"][1]
            if price > 1:
                return str(price)
            return ""
        return ""

    def get_item_need_type(self, index):
        item = self.get_index_by_index(index)
        if item:
            currency = item["price"][0]
            if currency in TEXTURETABLE:
                return TEXTURETABLE[currency]
        return "textures/items/iron_ingot"

    def get_item_reward_num(self, index):
        item = self.get_index_by_index(index)
        if item:
            reward_num = item["reward"]["num"]
            if reward_num > 1:
                return str(reward_num)
            return ""
        return ""

    def get_item_reward_name(self, index):
        item = self.get_index_by_index(index)
        if item:
            name = item["reward"]["name"]
            return name
        return ""

    def get_item_reward_id_aux(self, index):
        item = self.get_index_by_index(index)
        if item:
            item_name = item["reward"]["item"]
            if item_name in item_idaux_cache:
                return item_idaux_cache[item_name]
            if item_name in ITEM_TO_ID_TABLE:
                (newItemName, newAuxValue, enchanted) = ITEM_TO_ID_TABLE[item_name]
                info = ItemGetInfo(newItemName, newAuxValue, enchanted)
                if info:
                    id_aux = info["id_aux"]
                    item_idaux_cache[item_name] = id_aux
                    return id_aux
            elif item_name.endswith("_ENCHANTED"):
                item_name = item_name[:-10]
                enchanted = True
                if item_name in ITEM_TO_ID_TABLE:
                    (newItemName, newAuxValue, _) = ITEM_TO_ID_TABLE[item_name]
                    info = ItemGetInfo(newItemName, newAuxValue, enchanted)
                    if info:
                        id_aux = info["id_aux"]
                        item_idaux_cache[item_name] = id_aux
                        return id_aux
        return 65536
