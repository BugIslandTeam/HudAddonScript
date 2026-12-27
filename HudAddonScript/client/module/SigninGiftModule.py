# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from .BaseClientModule import BaseClientModule
from ...config.modConfig import ModName, RootDir

compFactory = clientApi.GetEngineCompFactory()
engineName = clientApi.GetEngineNamespace()
engineSystem = clientApi.GetEngineSystemName()
class SigninGiftModule(BaseClientModule):
    def __init__(self, system):
        super(SigninGiftModule, self).__init__(system)
        self.onRegister()

    def onRegister(self):
        self.listen("UiInitFinished", self.OnInitFinished)
        self.listen("UnLoadClientAddonScriptsBefore", self.Cleaning)
        self.ListenForEvent("PocketModerMod", "PocketModerClientSystem", "OpenSingin", self, self.OpenSingin)

    def Cleaning(self, event=None):
        ui = clientApi.GetUI(ModName, "signin_gift")
        if ui:
            ui.SetRemove()

    def OpenSingin(self, config):
        ui = clientApi.GetUI(ModName, "signin_gift")
        if not ui:
            clientApi.PushScreen(ModName, "signin_gift", {"module": self, "settings": config})
        else:
            ui.ReloadConfig(config)

    def OnInitFinished(self, event):
        clientApi.RegisterUI(ModName, "signin_gift", RootDir + ".client.ui.signin_gift.signin_gift", "signin_gift.sign_screen")

    def Singin(self, s_type):
        self.NotifyToServer("Singin", {"type": s_type})
