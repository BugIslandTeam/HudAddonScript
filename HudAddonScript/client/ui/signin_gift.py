# -*- coding: utf-8 -*-

import weakref
import mod.client.extraClientApi as clientApi

ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
ScreenNode = clientApi.GetScreenNodeCls()
compFactory = clientApi.GetEngineCompFactory()
BASEPATH = "/variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel"

class signin_gift(ScreenNode):
    def __init__(self, namespace, name, param):
        ScreenNode.__init__(self, namespace, name, param)
        self.module = None
        self.config = {}
        self._bg = "textures/ui/dialog_background_opaque"
        self._days = 0
        self._signed = False
        self._type = None
        if param and isinstance(param, dict):
            if "module" in param:
                module = param["module"]
                if isinstance(module, weakref.ProxyTypes):
                    self.module = module
                else:
                    self.module = weakref.proxy(param["module"])
            if "settings" in param:
                self.config = param["settings"]
                self.ReloadConfig()

    def ReloadConfig(self, config=None):
        if config:
            self.config = config
        if "bg" in self.config:
            self._bg = self.config["bg"]
        if "days" in self.config:
            self._days = self.config["days"]
        if "signed" in self.config:
            self._signed = self.config["signed"]
        if "type" in self.config:
            self._type = self.config["type"]

    def Create(self):
        if not self.config:
            self.SetRemove()

    def Update(self):
        pass

    def Destroy(self):
        pass

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.sign_in")
    def click_sign_in(self, args=None):
        if self.module:
            self.module.Singin(self._type)
        if not self._signed:
            self._signed = True
            self._days += 1
            self.UpdateScreen()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.close_node")
    def _click_at_close_node(self, args):
        clientApi.PopScreen()

    @ViewBinder.binding(ViewBinder.BF_BindString, "#signin_button_image")
    def signin_button_image(self):
        if self._signed:
            return "textures/ui/signin/signed_button"
        return "textures/ui/signin/unsigned_button"

    @ViewBinder.binding(ViewBinder.BF_BindString, "#signin_gift_bg_image")
    def signin_gift_bg_image(self):
        return self._bg

    @ViewBinder.binding_collection(ViewBinder.BF_BindBool, "signin_items", "#day_is_signed")
    def day_is_signed(self, index):
        return index < self._days
