# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from BaseClientModule import BaseClientModule
from HudAddonScript.config.modConfig import ModName, RootDir
from ...util.common import Singleton

compFactory = clientApi.GetEngineCompFactory()
class MarketConfig(object):
    __metaclass__ = Singleton
    ITEMNAMETABLE = {
    "heypixel:tarkov_apple": "heypixel:tarkov_can_of_apple",
    "heypixel:tarkov_carrot": "heypixel:tarkov_can_of_carrot",
    "heypixel:tarkov_can_of_potato": "heypixel:tarkov_can_of_potato",
    "heypixel:tarkov_can_of_mushroom": "heypixel:tarkov_can_of_mushroom",
    "heypixel:tarkov_beef": "heypixel:tarkov_can_of_beef",
    "heypixel:tarkov_rotten": "heypixel:tarkov_can_of_rotten",
    "heypixel:tarkov_potion1": "heypixel:tarkov_drink_energy_blueberry",
    "heypixel:tarkov_potion2": "heypixel:tarkov_drink_energy",
    "heypixel:tarkov_med1": "heypixel:tarkov_med1",
    "heypixel:tarkov_med2": "heypixel:tarkov_car_aid_kit",
    "heypixel:tarkov_med3": "heypixel:tarkov_med3",
    "heypixel:tarkov_med4": "heypixel:tarkov_bandage",
    "heypixel:tarkov_med5": "heypixel:tarkov_plaster",
    "heypixel:tarkov_解毒剂": "heypixel:tarkov_pain_killers",
    "heypixel:tarkov_arrow1": "heypixel:tarkov_arrow_wooden",
    "heypixel:tarkov_arrow2": "heypixel:tarkov_arrow_suishi",
    "heypixel:tarkov_arrow3": "heypixel:tarkov_arrow_chuanjia",
    "heypixel:tarkov_arrow5": "heypixel:tarkov_arrow_boom",
    "heypixel:tarkov_arrow6": "heypixel:tarkov_arrow_range",
    "heypixel:tarkov_arrow7": "heypixel:tarkov_arrow_potion",
    "heypixel:tarkov_arrow8": "heypixel:tarkov_arrow_power",
    "heypixel:tarkov_arrow9": "heypixel:tarkov_arrow_chuanjia2",
    "heypixel:tarkov_arrow10": "heypixel:tarkov_arrow_light",
    "heypixel:tarkov_quiver_Common": "heypixel:tarkov_quiver_common",
    "heypixel:tarkov_quiver1": "heypixel:tarkov_quiver_1",
    "heypixel:tarkov_quiver2": "heypixel:tarkov_quiver_2",
    "heypixel:tarkov_quiver3": "heypixel:tarkov_quiver_3",
    "heypixel:tarkov_quiver4": "heypixel:tarkov_quiver_4",
    "heypixel:tarkov_quiver5": "heypixel:tarkov_quiver_5",
    "heypixel:tarkov_quiver6": "heypixel:tarkov_quiver_6",
    "heypixel:tarkov_escape_KEY1": "heypixel:tarkov_key_card_security",
    "heypixel:tarkov_pack1": "heypixel:tarkov_pack_1",
    "heypixel:tarkov_pack2": "heypixel:tarkov_pack_2",
    "heypixel:tarkov_pack3": "heypixel:tarkov_pack_3",
    "heypixel:tarkov_pack4": "heypixel:tarkov_pack_4",
    "heypixel:tarkov_pack5": "heypixel:tarkov_pack_5",
    "heypixel:tarkov_pack6": "heypixel:tarkov_pack_6",
    "heypixel:tarkov_pack7": "heypixel:tarkov_pack_7",
    "heypixel:tarkov_pack8": "heypixel:tarkov_pack_8",
    "heypixel:tarkov_pack9": "heypixel:tarkov_pack_9",
    "heypixel:tarkov_pack10": "heypixel:tarkov_pack_10",
    "heypixel:tarkov_pack11": "heypixel:tarkov_pack_11",
    "heypixel:tarkov_pack12": "heypixel:tarkov_pack_12",
    "heypixel:tarkov_Name_tag": "heypixel:tarkov_id_tag",
    "heypixel:tarkov_build1": "heypixel:tarkov_adhesive",
    "heypixel:tarkov_build2": "heypixel:tarkov_steel_nail",
    "heypixel:tarkov_build3": "heypixel:tarkov_rubber",
    "heypixel:tarkov_build4": "heypixel:tarkov_circuit_board",
    "heypixel:tarkov_build5": "heypixel:tarkov_battery",
    "heypixel:tarkov_build6": "heypixel:tarkov_steel_plate",
    "heypixel:tarkov_build7": "heypixel:tarkov_synthetic_drop",
    "heypixel:tarkov_设计图-铁甲胸": "heypixel:tarkov_blueprint_iron_chestplate",
    "heypixel:tarkov_设计图-铁甲腿": "heypixel:tarkov_blueprint_iron_leggings",
    "heypixel:tarkov_设计图-铁甲头": "heypixel:tarkov_blueprint_iron_helmet",
    "heypixel:tarkov_设计图-铁甲鞋": "heypixel:tarkov_blueprint_iron_boots",
    "heypixel:tarkov_设计图-火矢弓": "heypixel:tarkov_blueprint_fire_bow",
    "heypixel:tarkov_补给箱-辅助装备": "heypixel:tarkov_box_fuzhu",
    "heypixel:tarkov_Box_diamond": "heypixel:tarkov_box_diamond",
    "heypixel:tarkov_Box_build": "heypixel:tarkov_box_build",
    "heypixel:tarkov_Box_item": "heypixel:tarkov_box_item",
    "heypixel:tarkov_Cooked_chicken": "minecraft:cooked_chicken",
    "heypixel:tarkov_cookle": "minecraft:cookie",
    "heypixel:tarkov_解毒剂": "minecraft:milk_bucket",
    "heypixel:tarkov_lb": "minecraft:leather_boots",
    "heypixel:tarkov_lc": "minecraft:leather_chestplate",
    "heypixel:tarkov_lh": "minecraft:leather_helmet",
    "heypixel:tarkov_ll": "minecraft:leather_leggings",
    "heypixel:tarkov_cb": "minecraft:chainmail_boots",
    "heypixel:tarkov_cc": "minecraft:chainmail_chestplate",
    "heypixel:tarkov_ch": "minecraft:chainmail_helmet",
    "heypixel:tarkov_cl": "minecraft:chainmail_leggings",
    "heypixel:tarkov_db": "minecraft:diamond_boots",
    "heypixel:tarkov_dc": "minecraft:diamond_chestplate",
    "heypixel:tarkov_dh": "minecraft:diamond_helmet",
    "heypixel:tarkov_dl": "minecraft:diamond_leggings",
    "heypixel:tarkov_gb": "minecraft:gold_boots",
    "heypixel:tarkov_gc": "minecraft:gold_chestplate",
    "heypixel:tarkov_gh": "minecraft:gold_helmet",
    "heypixel:tarkov_gl": "minecraft:gold_leggings",
    "heypixel:tarkov_ib": "minecraft:iron_boots",
    "heypixel:tarkov_ic": "minecraft:iron_chestplate",
    "heypixel:tarkov_ih": "minecraft:iron_helmet",
    "heypixel:tarkov_il": "minecraft:iron_leggings",
    "heypixel:tarkov_BP_helmet": "minecraft:chainmail_helmet",
    "heypixel:tarkov_BP_chestplate": "minecraft:chainmail_chestplate",
    "heypixel:tarkov_BP_leggings": "minecraft:chainmail_leggings",
    "heypixel:tarkov_BP_boots": "minecraft:chainmail_boots",
    "heypixel:tarkov_BP_helmet2": "minecraft:iron_helmet",
    "heypixel:tarkov_BP_chestplate2": "minecraft:iron_chestplate",
    "heypixel:tarkov_BP_leggings2": "minecraft:iron_leggings",
    "heypixel:tarkov_BP_boots2": "minecraft:iron_boots",
    "heypixel:tarkov_Crit_chestplate": "minecraft:iron_chestplate",
    "heypixel:tarkov_Crit_leggings": "minecraft:iron_leggings",
    "tarkov_Sword_kb": "minecraft:wooden_sword",
    "tarkov_sword1": "minecraft:wooden_sword",
    "tarkov_sword2": "minecraft:iron_sword",
    "tarkov_sword3": "minecraft:diamond_sword",
    "tarkov_动力斧": "minecraft:wooden_axe",
    "tarkov_endpeael": "minecraft:ender_pearl",
    "minecraft:cooked_chicken": "minecraft:cooked_chicken",
    "minecraft:cookie": "minecraft:cookie",
    "minecraft:milk_bucket": "minecraft:milk_bucket",
    "minecraft:leather_boots": "minecraft:leather_boots",
    "minecraft:leather_chestplate": "minecraft:leather_chestplate",
    "minecraft:leather_helmet": "minecraft:leather_helmet",
    "minecraft:leather_leggings": "minecraft:leather_leggings",
    "minecraft:chainmail_boots": "minecraft:chainmail_boots",
    "minecraft:chainmail_chestplate": "minecraft:chainmail_chestplate",
    "minecraft:chainmail_helmet": "minecraft:chainmail_helmet",
    "minecraft:chainmail_leggings": "minecraft:chainmail_leggings",
    "minecraft:diamond_boots": "minecraft:diamond_boots",
    "minecraft:diamond_chestplate": "minecraft:diamond_chestplate",
    "minecraft:diamond_helmet": "minecraft:diamond_helmet",
    "minecraft:diamond_leggings": "minecraft:diamond_leggings",
    "minecraft:gold_boots": "minecraft:gold_boots",
    "minecraft:gold_chestplate": "minecraft:gold_chestplate",
    "minecraft:gold_helmet": "minecraft:gold_helmet",
    "minecraft:gold_leggings": "minecraft:gold_leggings",
    "minecraft:iron_boots": "minecraft:iron_boots",
    "minecraft:iron_chestplate": "minecraft:iron_chestplate",
    "minecraft:iron_helmet": "minecraft:iron_helmet",
    "minecraft:iron_leggings": "minecraft:iron_leggings",
    "minecraft:wooden_sword": "minecraft:wooden_sword",
    "minecraft:iron_sword": "minecraft:iron_sword",
    "minecraft:diamond_sword": "minecraft:diamond_sword",
    "minecraft:wooden_axe": "minecraft:wooden_axe",
    "minecraft:ender_pearl": "minecraft:ender_pearl"
    }

    def __init__(self):
        self.slots = {}
        self.sorted_slots = []
        self.total_slot = 0

    def LoadConfig(self, config):
        self.config = config
        if "slots" in config:
            self.slots = config["slots"]
            self.sorted_slots = sorted(config["slots"].keys(), key=lambda d: config["slots"][d]["index"])
            self.total_slot = len(self.sorted_slots)


class TarkovMarketModule(BaseClientModule):
    def __init__(self, system):
        super(TarkovMarketModule, self).__init__(system)
        self.market = MarketConfig()
        self.onRegister()

    def onRegister(self):
        self.listen("UiInitFinished", self.OnUiInitFinished)
        self.listen("UnLoadClientAddonScriptsBefore", self.Cleaning)
        self.ListenForEvent("Tarkov", "TarkovServerSystem", "TarkovMarketConfigEvent", self, self.onReceiveConfig)
        self.ListenForEvent("Tarkov", "TarkovServerSystem", "TarkovMarketOpenEvent", self, self.onOpenMarket)
        self.ListenForEvent("Tarkov", "TarkovServerSystem", "TarkovMarketBuyInfoEvent", self, self.onReceiveResult)

    def OnUiInitFinished(self, args):
        clientApi.RegisterUI(ModName, "tarkov_market", RootDir + ".client.ui.tarkov_market.tarkov_market", "tarkov_market.market_screen")

    def Cleaning(self, args=None):
        ui = clientApi.GetUI(ModName, "tarkov_market")
        if ui:
            ui.SetRemove()

    def onReceiveConfig(self, config):
        self.market.LoadConfig(config)

    def onOpenMarket(self, event):
        ui = clientApi.GetUI(ModName, "tarkov_market")
        if not ui:
            clientApi.PushScreen(ModName, "tarkov_market", {"module": self, "settings": event})
        else:
            ui.LoadConfig(event)

    def onReceiveResult(self, event):
        ui = clientApi.GetUI(ModName, "tarkov_market")
        if ui:
            ui.GetPopUp(event["info"])

    def changeSelectType(self, newType):
        self.NotifyToServer("TarkovMarketOpenEvent", {"slot": newType})

    def buyItem(self, item, price):
        self.NotifyToServer("TarkovMarketBuyItemEvent", {item: price})

    def openToSell(self):
        self.NotifyToServer("TarkovMarketSellEvent", {})

    def useUpgrade(self):
        self.NotifyToServer("TarkovMarketUpgradeEvent", {})

    def getMyOrders(self):
        self.NotifyToServer("TarkovMarketOrderListEvent", {})
