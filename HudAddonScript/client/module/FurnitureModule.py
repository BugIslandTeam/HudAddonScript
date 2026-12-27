# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from .BaseClientModule import BaseClientModule
from ..manager.furniture import FurnitureManager
from ...config.modConfig import ModName, RootDir

compFactory = clientApi.GetEngineCompFactory()
engineName = clientApi.GetEngineNamespace()
engineSystem = clientApi.GetEngineSystemName()
class FurnitureModule(BaseClientModule):
    def __init__(self, system):
        super(FurnitureModule, self).__init__(system)
        self.mgr = FurnitureManager()
        self.onRegister()

    def onRegister(self):
        self.listen("UiInitFinished", self.OnUiInitFinished)
        self.ListenForEvent("Furniture", "FurnitureServerSystem", "SyncFurnitureEvent", self, self.onSyncFurnitureConfig)
        self.ListenForEvent("Furniture", "FurnitureServerSystem", "ConvertResultEvent", self, self.onConvertResultEvent)
        self.ListenForEvent("Furniture", "FurnitureServerSystem", "FurnitureOpenEvent", self, self.onOpenMenu)

    def onOpenMenu(self, config):
        self.mgr.refresh_money(config)
        ui = clientApi.GetUI(ModName, "furniture_change_menu")
        if not ui:
            clientApi.PushScreen(ModName, "furniture_change_menu", {"module": self})
        else:
            ui.UpdateNode()

    def onConvertResultEvent(self, event):
        result = event["result"]
        info = event.get("info")
        self.mgr.refresh_inventory()
        if info is not None:
            ui = clientApi.GetUI(ModName, "furniture_change_menu")
            if ui:
                ui.popup_text(str(info))

    def onSyncFurnitureConfig(self, config):
        self.mgr.loadConfig(config)

    def OnUiInitFinished(self, args):
        clientApi.RegisterUI(ModName, "furniture_change_menu", RootDir + ".client.ui.furniture_change_menu.furniture_change_menu", "furniture_change_menu.furniture_change_screen")

    def ConvertFurniture(self, origin, target, slot, priceType):
        self.NotifyToServer("ConvertFurnitureEvent", {"from": origin, "to": target, "slot": slot, "priceType": priceType})

    def BuyFurniture(self, target, priceType):
        self.NotifyToServer("BuyFurnitureEvent", {"to": target, "priceType": priceType})
