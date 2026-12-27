# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from HudAddonScript.config.modConfig import ModName, ClientSystemName

compFactory = clientApi.GetEngineCompFactory()
IS_SCREEN_PROXY = True

if hasattr(clientApi, "GetUIScreenProxyCls"):
    CustomUIScreenProxy = clientApi.GetUIScreenProxyCls()
else:
    IS_SCREEN_PROXY = False

    CustomUIScreenProxy = clientApi.GetCustomUIControlProxyCls()
ViewBinder = clientApi.GetViewBinderCls()
class chat_screen_proxy(CustomUIScreenProxy):
    screenNode = None
    def __init__(self, customData, customUIControl):
        if IS_SCREEN_PROXY:
            (screenName, screenNode) = (customData, customUIControl)
            CustomUIScreenProxy.__init__(self, screenName, screenNode)
            self.gui = None
        else:
            CustomUIScreenProxy.__init__(self, customData, customUIControl)
            self.gui = getattr(clientApi, "__builtins__")["__import__"]("gui")

    def OnCreate(self):
        if self.gui:
            self.gui.add_button_handler("current", "button.use_horn", self, self.OpenHorn, 0)

    def OnDestroy(self):
        pass

    def OnTick(self):
        pass

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.use_horn")
    def OpenHorn(self, args):
        system = clientApi.GetSystem(ModName, ClientSystemName)
        if system and hasattr(system, "HornClientModule"):
            module = system.HornClientModule
            module.tryOpenHornEdit()
