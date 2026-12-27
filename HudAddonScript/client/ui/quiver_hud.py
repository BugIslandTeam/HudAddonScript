# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi

ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
ScreenNode = clientApi.GetScreenNodeCls()
compFactory = clientApi.GetEngineCompFactory()
BASEPATH = "/variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel"
QUIVER_BASE_PATH = BASEPATH + "/root_panel/quiver_hud_panel"
QUIVER_BUTTON_PATH = QUIVER_BASE_PATH + "/quiver_button"

class quiver_hud(ScreenNode):
    def __init__(self, namespace, name, param):
        ScreenNode.__init__(self, namespace, name, param)
        self.module = None
        if isinstance(param, dict) and "module" in param:
            self.module = param["module"]

    def Create(self):
        control = self.GetBaseUIControl(QUIVER_BUTTON_PATH)
        if control:
            button = control.asButton()
            button.AddTouchEventParams({"isSwallow": True})
            button.SetButtonTouchUpCallback(self.click_up_quiver_button)

    def click_up_quiver_button(self, args):
        if self.module:
            self.module.ShowQuiverManager()
