# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from BaseClientModule import BaseClientModule
from HudAddonScript.client.manager.bedwar import BedwarShopManager
from HudAddonScript.client.ui.bedwar_shop import BedwarShop
from ...util.listen import UnLoadClientAddonScriptsBefore

compFactory = clientApi.GetEngineCompFactory()
PlayCustomMusic = compFactory.CreateCustomAudio(clientApi.GetLevelId()).PlayCustomMusic
SHOP_LIST = ["方块", "剑", "护甲", "工具", "弓", "特殊物品", "药水"]

class BedwarShopModule(BaseClientModule):
    def __init__(self, system):
        super(BedwarShopModule, self).__init__(system)
        self.shop_mgr = BedwarShopManager()
        self.onRegister()

    def onRegister(self):
        self.listen("UiInitFinished", self.OnUiInitFinished)
        self.listen(UnLoadClientAddonScriptsBefore, self.Cleaning)
        self.ListenForEvent("PocketModerMod", "PocketModerClientSystem", "NBedwarShopConfigSync", self, self.OnSyncBedwarShopConfig)
        self.ListenForEvent("PocketModerMod", "PocketModerClientSystem", "NBedwarShopConfigSyncA", self, self.OnSyncBedwarShopConfigA)
        self.ListenForEvent("PocketModerMod", "PocketModerClientSystem", "NBedwarPlayerCurrency", self, self.OnGetPlayerCurrency)
        self.ListenForEvent("PocketModerMod", "PocketModerClientSystem", "NBedwarOpenShop", self, self.OnOpenShop)
        self.ListenForEvent("PocketModerMod", "PocketModerClientSystem", "NBedwarOrderResult", self, self.OnOderResult)

    def OnUiInitFinished(self, args):
        BedwarShop.register("bedwar_shop.main")

    def NotifyServerConfigInited(self):
        self.NotifyToServer("NBedwarsConfigOkEvent", {})

    def PlayerWantToBuy(self, shop_index, index):
        shop_name = self.shop_mgr.shop_keys[shop_index]
        if SHOP_LIST[shop_index] == "工具":
            self.NotifyToServer("NBedwarsBuyItemEvent", {
    "shop": shop_name,
    "index": index,
    "type": self.shop_mgr.shop_config[shop_index][index]["reward"]["item"].replace("_ENCHANTED", "")
    })
        else:
            self.NotifyToServer("NBedwarsBuyItemEvent", {"shop": shop_name, "index": index})

    def PlayerWantUseOld(self):
        self.NotifyToServer("NBedwarsSwitchToOldVersion", {})

    def PlayerWantEditPrev(self):
        self.NotifyToServer("NBedwarsClickPrevChange", {})

    def OnOpenShop(self, args=None):
        ui = BedwarShop.get_instance()
        if ui:
            return
        self.shop_mgr.reset_index()
        BedwarShop.push_screen(module=self)

    def OnOderResult(self, args):
        success = args["result"]
        message = args["message"] if "message" in args else "§a购买成功!" if success else "§c资源不足，购买失败"
        if success:
            PlayCustomMusic("random.orb", entityId=self.playerId)
        else:
            PlayCustomMusic("random.break", entityId=self.playerId)
        ui = BedwarShop.get_instance()
        if ui:
            ui.ShowNotify(message)

    def OnSyncBedwarShopConfig(self, args):
        self.shop_mgr.clear()
        print "初始化shop配置成功",
        print args
        self._LoadShopConfig(args["shop"], ignore_unknown=True)
        self.NotifyServerConfigInited()

    def OnSyncBedwarShopConfigA(self, args):
        self._LoadShopConfig(args["shop"])
        self.NotifyServerConfigInited()

    def _LoadShopConfig(self, shops, ignore_unknown=False):
        for (shop_type, items) in shops.iteritems():
            if isinstance(shop_type, unicode):
                shop_type = shop_type.encode("utf-8")
            (shop_name, _, display_name) = shop_type.partition("-")
            if ignore_unknown and shop_name not in SHOP_LIST:
                continue
            index = SHOP_LIST.index(shop_name)
            self.shop_mgr.clear_index(index)
            self.shop_mgr.shop_keys[index] = shop_type
            self.shop_mgr.shop_labels[index] = display_name
            for item in items:
                price = item["price"].items()[0]
                self.shop_mgr.add_goods(index, price, item["reward"])

    def OnGetPlayerCurrency(self, args):
        for (key, value) in args["player"].iteritems():
            self.shop_mgr.set_currency(key, value)

    def Cleaning(self, args=None):
        ui = BedwarShop.get_instance()
        if ui:
            ui.SetRemove()
