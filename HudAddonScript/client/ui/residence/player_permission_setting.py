# -*- coding: utf-8 -*-

from copy import deepcopy
import mod.client.extraClientApi as clientApi
from HudAddonScript.client.manager.residence import ResidenceManager, PlayerPermission
from ....util.common import catch

compFactory = clientApi.GetEngineCompFactory()
Gamecomp = compFactory.CreateGame(clientApi.GetLevelId())
ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
ScreenNode = clientApi.GetScreenNodeCls()
BASEPATH = "/variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel"
TITLE_LABEL_PATH = BASEPATH + "/root_panel/content/title_panel/title"

class player_permission_setting(ScreenNode):
    player_permission = None
    @catch
    def __init__(self, namespace, name, param):
        super(player_permission_setting, self).__init__(namespace, name, param)
        self.resmgr = ResidenceManager()
        self.player_permission = None
        self.temp_flags = {}
        if param and isinstance(param, dict):
            self.module = param.get("module")
            config = param.get("settings")
            if config and isinstance(config, dict):
                self.player_permission = PlayerPermission(**config)

    def UpdateConfig(self, config=None):
        if config:
            self.player_permission.reload_config(config)
        self.temp_flags = deepcopy(self.player_permission.flags)
        text = "正在设置 {} 在 {} 的权限".format(self.player_permission.player, self.player_permission.name)
        self.GetBaseUIControl(TITLE_LABEL_PATH).asLabel().SetText(text)
        self.UpdateScreen()

    @catch
    def Create(self):
        if not self.player_permission or not self.module:
            clientApi.PopScreen()
            return
        self.UpdateConfig()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "player_permission_setting.close")
    def cilck_close(self, args):
        clientApi.PopScreen()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "player_permission_setting.submit_permission")
    def click_submit_permission(self, args):
        self.FindFlagChange()
        clientApi.PopScreen()

    def FindFlagChange(self):
        changed = {}
        for flag in self.player_permission.flags:
            newflag = self.temp_flags[flag]
            if newflag != self.player_permission.flags[flag]:
                changed[flag] = newflag
        if changed and self.module:
            self.module.TryChangePlayerFlag(self.player_permission.name, self.player_permission.player, changed)

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#res_permission_size")
    def res_permission_size(self):
        return self.player_permission.total_flag_size

    @ViewBinder.binding_collection(ViewBinder.BF_BindBool, "res_permission_items", "#has_set")
    def flag_has_set(self, index):
        flag = self.player_permission.flags_list[index]
        if self.temp_flags[flag] is None:
            return False
        return True

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "player_permission_setting.set_permission")
    def click_set_permission(self, args):
        index = args["#collection_index"]
        flag = self.player_permission.flags_list[index]
        if self.temp_flags[flag] is None:
            self.temp_flags[flag] = False

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "res_permission_items", "#permission_name")
    def get_res_flag_name(self, index):
        flag = self.player_permission.flags_list[index]
        flag_config = self.resmgr.lang.get(flag)
        if flag_config:
            return flag_config["name"]
        return flag

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "res_permission_items", "#permission_description")
    def get_res_flag_description(self, index):
        flag_config = self.resmgr.lang.get(self.player_permission.flags_list[index])
        if flag_config:
            return flag_config["description"]
        return ""

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "#on_res_permission_toggle_change")
    def on_res_permission_toggle_change(self, args):
        index = args["index"]
        flag = self.player_permission.flags_list[index]
        state = args["state"]
        self.temp_flags[flag] = state
        return ViewRequest.Refresh

    @ViewBinder.binding_collection(ViewBinder.BF_BindBool, "res_permission_items", "#get_permission_toggle_state")
    def get_permission_toggle_state(self, index):
        flag = self.player_permission.flags_list[index]
        if self.temp_flags[flag]:
            return True
        return False
