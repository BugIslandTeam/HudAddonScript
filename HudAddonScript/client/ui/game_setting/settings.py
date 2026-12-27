# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from HudAddonScript.client.ui.game_setting.cross_hair_adjuster import CrossHairAdjusterScreen
from HudAddonScript.client.ui.game_setting.mixin.global_setting import GlobalSettingMixin
from HudAddonScript.client.ui.game_setting.mixin.resource_manager import ResourceManagerMixin
from HudAddonScript.config.modConfig import ModName
from HudAddonScript.util.common import catch

compFactory = clientApi.GetEngineCompFactory()
gameComp = compFactory.CreateGame(clientApi.GetLevelId())
ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
ScreenNode = clientApi.GetScreenNodeCls()
BASEPATH = "/variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel"

class game_settings(GlobalSettingMixin, ResourceManagerMixin, ScreenNode):
    @catch
    def __init__(self, namespace, name, param):
        super(game_settings, self).__init__(namespace, name, param)
        self._need_update = False
        self.module = None
        self.toggle_selected = 0
        self.resource_manager_available = False
        self.resource_manager_tab_text = "资源包管理"
        if param and isinstance(param, dict):
            self.module = param.get("module")
            self.toggle_selected = param.get("default", 0)
            self.resource_manager_available = self.toggle_selected == 1

    def SetResourceManagerAvailable(self):
        self.resource_manager_available = True
        self.resource_manager_tab_text = "资源包管理"

    def CanOpenResourceManager(self):
        return self.resource_manager_available

    @ViewBinder.binding(ViewBinder.BF_BindString, "#resource_manager_tab_text")
    def get_resource_manager_tab_text(self):
        return self.resource_manager_tab_text

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "sound_show_toggle")
    def on_sound_show_toggle_toggle_change(self, args):
        state = args["state"]
        print "state",
        print state
        self.global_setting.sound_show = state
        return ViewRequest.Refresh

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#sound_show_toggle_state")
    def get_sound_show_toggle_toggle_state(self):
        return self.global_setting.sound_show

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "horn_hide_toggle")
    def on_horn_hide_toggle_toggle_change(self, args):
        state = args["state"]
        self.global_setting.horn_hide = state
        return ViewRequest.Refresh

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#horn_hide_toggle_state")
    def get_horn_hide_toggle_toggle_state(self):
        return self.global_setting.horn_hide

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "setting_left_navigation_toggle")
    def on_setting_left_navigation_toggle_change(self, args):
        index = args["index"]
        state = args["state"]
        if state and index == 1 and self.module and not self.CanOpenResourceManager():
            self.resource_manager_tab_text = "§c(仅大厅可用)"
            self.toggle_selected = 0
            return ViewRequest.Refresh
        self.toggle_selected = index
        return ViewRequest.Refresh

    @ViewBinder.binding_collection(ViewBinder.BF_BindBool, "setting_left_navigation", "#setting_left_navigation_toggle_state")
    def get_setting_left_navigation_toggle_state(self, index):
        return index == self.toggle_selected

    def UploadResourcepackChange(self):
        if self.module:
            if self.resource_manager.changed:
                self.module.UpdateResourcepack(self.resource_manager.enabled_resources)
            self.module.UpdateGlobalSetting()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.close_node")
    def close_node(self, args=None):
        self.global_setting.save()
        self.UploadResourcepackChange()
        clientApi.PopScreen()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.cross_hair_button")
    def cross_hair_button(self, args=None):
        node = CrossHairAdjusterScreen.get_instance()
        if not node:
            CrossHairAdjusterScreen.push_screen()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.open_adjuster")
    def open_adjuster(self, args=None):
        ui = clientApi.GetUI(ModName, "game_helper_adjuster")
        if not ui:
            clientApi.PushScreen(ModName, "game_helper_adjuster")

    @catch
    def Create(self):
        self.resource_manager.make_backup()

    def UpdateNode(self):
        self._need_update = True

    def Update(self):
        if self._need_update:
            self._need_update = False
            self.UpdateScreen()
