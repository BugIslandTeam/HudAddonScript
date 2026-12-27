# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from .BaseClientModule import BaseClientModule
from ...util.listen import UiInitFinished

class PocketModerClientModule(BaseClientModule):
    def __init__(self, system):
        super(PocketModerClientModule, self).__init__(system)
        self.onRegister()

    def onRegister(self):
        self.listen(UiInitFinished, self.OnUiInitFinished)
        self.listen_to_pocket_mod("ClientLoginFinishedEvent", self.ClientLoginFinishedEvent)

    def OnUiInitFinished(self, args=None):
        self.NotifyToServer("PlayerFirstLoginEvent", {})

    def ClientLoginFinishedEvent(self, args=None):
        self.NotifyToServer("ClientLoginFinishedEvent", {"platform": clientApi.GetPlatform()})
