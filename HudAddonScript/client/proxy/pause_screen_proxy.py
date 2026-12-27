# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
import weakref
from HudAddonScript.config.modConfig import ModName, ClientSystemName

CustomUIScreenProxy = clientApi.GetUIScreenProxyCls()
ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
class pause_screen_proxy(CustomUIScreenProxy):
    screenNode = None
    def __init__(self, screenName, screenNode):
        CustomUIScreenProxy.__init__(self, screenName, screenNode)
        self.module = None
        self.show_update_log = False
        system = clientApi.GetSystem(ModName, ClientSystemName)
        if system and hasattr(system, "GameSettingsModule"):
            self.module = weakref.proxy(system.GameSettingsModule)

    def OnCreate(self):
        if self.module:
            self.module.instance = self

    def OnDestroy(self):
        if self.module and self.module.instance is self:
            self.module.instance = None

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.open_bjd_setting")
    def OpenBjdSetting(self, args):
        if self.module and self.module.instance is self:
            clientApi.PopTopUI()
            if self.module:
                self.module.OpenGlobalSetting()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.hudaddon_toggle_info_panel")
    def ToggleInfoPanel(self, args):
        if not self.HasUpdateLog():
            return ViewRequest.Refresh
        self.show_update_log = not self.show_update_log
        return ViewRequest.Refresh

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#hudaddon.update_log_visible")
    def getUpdateLogVisible(self):
        if self.show_update_log and not self.HasUpdateLog():
            self.show_update_log = False
        return self.show_update_log and self.HasUpdateLog()

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#hudaddon.info_toggle_visible")
    def getInfoToggleVisible(self):
        return self.HasUpdateLog()

    @ViewBinder.binding(ViewBinder.BF_BindString, "#hudaddon.info_toggle_text")
    def getInfoToggleText(self):
        if self.show_update_log:
            return "玩家列表"
        return "更新日志"

    @ViewBinder.binding(ViewBinder.BF_BindString, "#hudaddon.update_log_text")
    def getUpdateLogText(self):
        if self.module:
            return self.module.GetUpdateLogText()
        return ""

    def HasUpdateLog(self):
        return bool(self.module and self.module.HasUpdateLog())

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#hudaddon.general_setting_button_visible")
    def getGeneralSettingButtonVisible(self):
        return False
