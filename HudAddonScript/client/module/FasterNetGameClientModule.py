# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from .BaseClientModule import BaseClientModule
from ...util.listen import UiInitFinished

class FasterNetGameClientModule(BaseClientModule):
    def __init__(self, system):
        super(FasterNetGameClientModule, self).__init__(system)
        self.onRegister()

    def onRegister(self):
        self.listen(UiInitFinished, self.OnLoadFinish)
        self.listen_to_pocket_mod("SetReconnectNetgameEvent", self.SetReconnectSetting)
        self.listen_to_pocket_mod("SetKeepResourceWhenTransfer", self.SetKeepResourceSetting)

    def OnLoadFinish(self, args=None):
        clientApi.SetEnableReconnectNetgame(True)
        clientApi.SetKeepResourceWhenTransfer(True)

    def SetReconnectSetting(self, args):
        if args.get("ReconnectInfo"):
            clientApi.SetEnableReconnectNetgame(True)
        else:
            clientApi.SetEnableReconnectNetgame(False)

    def SetKeepResourceSetting(self, args):
        if args.get("KeepResourceInfo"):
            clientApi.SetKeepResourceWhenTransfer(True)
        else:
            clientApi.SetKeepResourceWhenTransfer(False)
