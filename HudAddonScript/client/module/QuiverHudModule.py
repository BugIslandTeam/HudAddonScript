# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from .BaseClientModule import BaseClientModule
from ...config.modConfig import ModName, RootDir

compFactory = clientApi.GetEngineCompFactory()
engineName = clientApi.GetEngineNamespace()
engineSystem = clientApi.GetEngineSystemName()
NativeScreenManager = clientApi.GetNativeScreenManagerCls()
NativeScreenDataType = clientApi.GetMinecraftEnum().NativeScreenDataType
manager = NativeScreenManager.instance()
class QuiverHudModule(BaseClientModule):
    def __init__(self, system):
        super(QuiverHudModule, self).__init__(system)
        self.visible = False
        self.instance = None
        self.onRegister()

    def onRegister(self):
        self.listen("UiInitFinished", self.OnInitFinished)
        self.ListenForEvent("PocketModerMod", "PocketModerClientSystem", "ClientLoginFinishedEvent", self, self.CloseHud)
        self.ListenForEvent("Tarkov", "TarkovServerSystem", "TarkovShowHudEvent", self, self.ShowHud)

    def ProxyRegister(self, regist=True):
        if regist:
            manager.RegisterScreenProxy("crafting.inventory_screen", RootDir + ".client.proxy.inventory_screen_proxy.inventory_screen_proxy")
            manager.RegisterScreenProxy("crafting_pocket.inventory_screen_pocket", RootDir + ".client.proxy.inventory_screen_proxy.inventory_screen_proxy")
        else:
            manager.UnRegisterScreenProxy("crafting.inventory_screen", RootDir + ".client.proxy.inventory_screen_proxy.inventory_screen_proxy")
            manager.UnRegisterScreenProxy("crafting_pocket.inventory_screen_pocket", RootDir + ".client.proxy.inventory_screen_proxy.inventory_screen_proxy")

    def Destroy(self):
        self.ProxyRegister(regist=False)

    def OnInitFinished(self, event=None):
        clientApi.RegisterUI(ModName, "quiver_hud", RootDir + ".client.ui.quiver_hud.quiver_hud", "quiver_hud.main")
        if self.visible:
            self.ProxyRegister()

    def CloseHud(self, event=None):
        if self.visible:
            self.ProxyRegister(regist=False)
        self.visible = False
        ui = clientApi.GetUI(ModName, "quiver_hud")
        if ui:
            ui.SetRemove()

    def ShowHud(self, event=None):
        if not self.visible:
            self.ProxyRegister()
        self.visible = True
        ui = clientApi.GetUI(ModName, "quiver_hud")
        if not ui:
            clientApi.CreateUI(ModName, "quiver_hud", {"isHud": 1, "module": self})

    def ShowQuiverManager(self):
        self.NotifyToServer("TarkovOpenQuiverList", {})
