# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from mod.common.minecraftEnum import ItemPosType
from HudAddonScript.client.manager.utils import GetItemInfoByName
from HudAddonScript.util.common import Singleton

compFactory = clientApi.GetEngineCompFactory()
class FurnitureManager(object):
    __metaclass__ = Singleton
    def __init__(self):
        self.group_configs = {"INVENTORY": {"order": 0, "display": "背包"}}
        self.furniture_configs = {}
        self.group_list = ["INVENTORY"]
        self.total_group_size = 1
        self.group_items = {}
        self.convert_types = {}
        self.player_convertible_items = {}
        self.money = {}
        self.money_text = ""

    def loadConfig(self, config):
        if "furnitures" in config:
            for item in config["furnitures"]:
                identifier = item["identifier"]
                self.furniture_configs[identifier] = item
        if "groupInfo" in config:
            for group in config["groupInfo"]:
                self.group_configs[group] = config["groupInfo"][group]
        self.refresh_money(config)
        self.refresh()

    def refresh_money(self, config):
        if "economy" in config:
            for item in config["economy"]:
                self.money[item["name"]] = item
            self.money_text = "  ".join(("{}:{}".format(item["display"], item["amount"]) for item in config["economy"]))

    def refresh(self):
        self.group_list = sorted(self.group_configs.keys(), key=lambda d: self.group_configs[d].get("order", 99))
        self.total_group_size = len(self.group_list)
        for group in self.group_list:
            if group in self.group_items:
                del self.group_items[group][:]
                continue
            self.group_items[group] = []
        for identifier in self.furniture_configs:
            item_config = self.furniture_configs[identifier]
            group = item_config["group"]
            if group not in self.group_items:
                continue
            self.group_items[group].append(identifier)
            convert_type = item_config["type"]
            if convert_type == "":
                continue
            if convert_type not in self.convert_types:
                self.convert_types[convert_type] = []
            self.convert_types[convert_type].append(identifier)
            if "convertPrice" in item_config:
                for key in item_config["convertPrice"]:
                    item_config["convertPrice"][key]["__text__"] = self.make_price_text(item_config["convertPrice"][key])
            if "buyPrice" in item_config:
                for key in item_config["buyPrice"]:
                    item_config["buyPrice"][key]["__text__"] = self.make_price_text(item_config["buyPrice"][key])
        for group in self.group_items:
            self.group_items[group].sort(key=lambda d: self.furniture_configs[d].get("order", 99))
        for convert_type in self.convert_types:
            self.convert_types[convert_type] = sorted(set(self.convert_types[convert_type]), key=lambda d: self.furniture_configs[d].get("order", 99))
        self.refresh_inventory()

    def make_price_text(self, price):
        lores = []
        if "lore" in price:
            lores.extend(price["lore"])
        if "cost" in price:
            for (name, value) in price["cost"].items():
                if name in self.money:
                    lores.append("{} §r* §e{}§r".format(self.money[name]["display"], value))
                    continue
                if name in self.furniture_configs:
                    lores.append("{} §r* §e{}§r".format(self.furniture_configs[name]["display_name"], value))
                    continue
                info = GetItemInfoByName(name)
                if info:
                    lores.append("{} §r* §e{}§r".format(info["itemName"], value))
                    continue
                lores.append("{} §r* §e{}§r".format(name, value))
        return "\n".join(lores)

    def refresh_inventory(self):
        playerItemComp = compFactory.CreateItem(clientApi.GetLocalPlayerId())
        if hasattr(playerItemComp, "GetPlayerAllItems"):
            inventory_items = playerItemComp.GetPlayerAllItems(ItemPosType.INVENTORY)
            self.player_convertible_items.clear()
            for item in inventory_items:
                if item:
                    name = item["newItemName"]
                    if name in self.furniture_configs:
                        convert_type = self.furniture_configs[name]["type"]
                        if len(self.convert_types[convert_type]) > 1:
                            self.player_convertible_items[name] = item["count"] if name not in self.player_convertible_items else self.player_convertible_items[name] + item["count"]
            del self.group_items["INVENTORY"][:]
            if self.player_convertible_items:
                self.group_items["INVENTORY"].extend(sorted(self.player_convertible_items.iterkeys(), key=lambda d: self.furniture_configs[d].get("order", 99)))

    @staticmethod
    def getSlot(itemName):
        playerItemComp = compFactory.CreateItem(clientApi.GetLocalPlayerId())
        if hasattr(playerItemComp, "GetPlayerAllItems"):
            inventory_items = playerItemComp.GetPlayerAllItems(ItemPosType.INVENTORY)
            for (slot, item) in enumerate(inventory_items):
                if item and item["newItemName"] == itemName:
                    return slot
        return -1

    def get_converts_by_item_name(self, item_name):
        if item_name in self.furniture_configs:
            item = self.furniture_configs[item_name]
            convert_type = item["type"]
            if convert_type in self.convert_types:
                return [name for name in self.convert_types[convert_type] if name != item_name]
        return []
