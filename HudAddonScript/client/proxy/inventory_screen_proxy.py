# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
import weakref
from HudAddonScript.config.modConfig import ModName, ClientSystemName

CustomUIScreenProxy = clientApi.GetUIScreenProxyCls()
ViewBinder = clientApi.GetViewBinderCls()
class inventory_screen_proxy(CustomUIScreenProxy):
    screenNode = None
    def __init__(self, screenName, screenNode):
        CustomUIScreenProxy.__init__(self, screenName, screenNode)
        self.module = None
        system = clientApi.GetSystem(ModName, ClientSystemName)
        if system and hasattr(system, "QuiverHudModule"):
            self.module = weakref.proxy(system.QuiverHudModule)

    def OnCreate(self):
        if self.module:
            self.module.instance = self

    def OnDestroy(self):
        if self.module and self.module.instance is self:
            self.module.instance = None

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.open_quiver_manager")
    def OpenQuiverManager(self, args):
        if self.module and self.module.instance is self:
            clientApi.PopTopUI()
            if self.module:
                self.module.ShowQuiverManager()

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#is_quiver_button_visible")
    def is_quiver_button_visible(self):
        if self.module:
            return self.module.visible
        return False
