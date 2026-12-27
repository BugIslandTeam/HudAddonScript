# -*- coding: utf-8 -*-

from copy import deepcopy
import mod.client.extraClientApi as clientApi
from HudAddonScript.client.manager.residence import ResidenceManager, LocalPlayerManager, Residence
from ....util.common import catch

compFactory = clientApi.GetEngineCompFactory()
Gamecomp = compFactory.CreateGame(clientApi.GetLevelId())
ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
ScreenNode = clientApi.GetScreenNodeCls()
BASEPATH = "/variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel"
POPUP_PANEL_PATH = BASEPATH + "/popup"
RES_NAME_LABEL_PATH = BASEPATH + "/content/left_side/sub/infomation_panel/border/info"
RES_ENTER_MESSAGE_EDIT_BOX_PATH = BASEPATH + "/content/right_side/content/message_tab_content/content/message_panel/contents/enter_message/input"
RES_LEAVE_MESSAGE_EDIT_BOX_PATH = BASEPATH + "/content/right_side/content/message_tab_content/content/message_panel/contents/leave_message/input"
PLAYER_MANAGE_EDIT_BOX_PATH = BASEPATH + "/content/right_side/content/player_manage_tab_content/content/local_players_panel/local_players/by_player_name"
SELL_EDIT_BOX_PATH = BASEPATH + "/content/right_side/content/sell_tab_content/content/by_player_name_panel/by_player_name"
DELETE_TITLE_LABEL_PATH = BASEPATH + "/content/right_side/content/delete_tab_content/content/confirm_info_panel/content/title/text"
DELETE_INFO_LABEL_PATH = BASEPATH + "/content/right_side/content/delete_tab_content/content/confirm_info_panel/content/info/text"
DELETE_CONFIRM_EDIT_BOX_PATH = BASEPATH + "/content/right_side/content/delete_tab_content/content/confirm_input_panel/confirm_input"
CONFIRM_TEXT = "我确认删除领地"

class residence_settings(ScreenNode):
    residence = None
    @catch
    def __init__(self, namespace, name, param):
        super(residence_settings, self).__init__(namespace, name, param)
        self.module = None
        self.resmgr = ResidenceManager()
        self.lpmgr = LocalPlayerManager()
        self.sell_confirm = False
        self.sell_target = None
        self.delete_confirm = False
        self.temp_flags = {}
        self.popups = []
        self.popup_hide_timer = None
        self.selecting_toggle_index = 0
        if param and isinstance(param, dict):
            self.module = param.get("module")
            self.residence = param.get("residence")

    @property
    def residence_name(self):
        return self.residence.name

    @property
    def residence_owner(self):
        return self.residence.owner

    def UpdateConfig(self, config=None):
        if config:
            self.residence.init(config)
        self.ResetFlags()
        self.GetBaseUIControl(RES_NAME_LABEL_PATH).asLabel().SetText(self.residence.info_text)
        self.GetBaseUIControl(DELETE_TITLE_LABEL_PATH).asLabel().SetText(self.residence.delete_title_text)
        self.GetBaseUIControl(DELETE_INFO_LABEL_PATH).asLabel().SetText(self.residence.delete_info_text)
        self.GetBaseUIControl(RES_ENTER_MESSAGE_EDIT_BOX_PATH).asTextEditBox().SetEditText(self.residence.enter_message)
        self.GetBaseUIControl(RES_LEAVE_MESSAGE_EDIT_BOX_PATH).asTextEditBox().SetEditText(self.residence.leave_message)
        self.UpdateScreen()

    @catch
    def Create(self):
        if not self.residence:
            clientApi.PopScreen()
            return
        try:
            self.UpdateConfig()
            if self.module:
                self.module.OpenGetPlayerTimer()
        except:
            pass

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "setting_tabs")
    def on_setting_tab_toggle_change(self, args):
        index = args["index"]
        state = args["state"]
        if state:
            if self.selecting_toggle_index == 1 and index != 1:
                self.ResetFlags()
            self.selecting_toggle_index = index

    @ViewBinder.binding(ViewBinder.BF_BindString, "#residence_info_text")
    def get_residence_info_text(self):
        return self.residence.info_text

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "residence_settings.confirm_message_change")
    def Confirm_Message_Change(self, args):
        change = {}
        enter_message = self.GetBaseUIControl(RES_ENTER_MESSAGE_EDIT_BOX_PATH).asTextEditBox().GetEditText()
        if enter_message == "***" or not Gamecomp.CheckWordsValid(enter_message):
            self.GetBaseUIControl(RES_ENTER_MESSAGE_EDIT_BOX_PATH).asTextEditBox().SetEditText(self.residence.enter_message)
            self.GetPopup("§c非法的进入消息，请修改!")
            return
        if enter_message != self.residence.enter_message:
            change["enter"] = enter_message
        leave_message = self.GetBaseUIControl(RES_LEAVE_MESSAGE_EDIT_BOX_PATH).asTextEditBox().GetEditText()
        if leave_message == "***" or not Gamecomp.CheckWordsValid(leave_message):
            self.GetBaseUIControl(RES_LEAVE_MESSAGE_EDIT_BOX_PATH).asTextEditBox().SetEditText(self.residence.leave_message)
            self.GetPopup("§c非法的离开消息，请修改!")
            return
        if leave_message != self.residence.leave_message:
            change["leave"] = leave_message
        if self.module:
            self.module.ResidenceMessageChangeEvent(self.residence_name, **change)

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "residence_settings.confirm_permission_change")
    def Confirm_Permission_Change(self, args):
        self.FindFlagChange()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "residence_settings.close")
    def cilck_close(self, args):
        clientApi.PopScreen()

    def Destroy(self):
        if self.module:
            self.module.CloseGetPlayerTimer()
        self.lpmgr.clear()

    def FindFlagChange(self):
        changed = {}
        for flag in self.residence.flags_list:
            newflag = self.temp_flags[flag]
            if newflag != self.residence.flags[flag]:
                changed[flag] = newflag
        if changed and self.module:
            self.module.TryChangeResidenceFlags(self.residence_name, changed)

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#res_permission_size")
    def res_permission_size(self):
        return self.residence.permission_size

    @ViewBinder.binding_collection(ViewBinder.BF_BindBool, "res_permission_items", "#has_set")
    def flag_has_set(self, index):
        flag = self.residence.flags_list[index]
        if self.temp_flags[flag] is None:
            return False
        return True

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "residence_settings.set_permission")
    def click_set_permission(self, args):
        index = args["#collection_index"]
        flag = self.residence.flags_list[index]
        if self.temp_flags[flag] is None:
            self.temp_flags[flag] = False

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "res_permission_items", "#permission_name")
    def get_res_flag_name(self, index):
        flag = self.residence.flags_list[index]
        flag_config = self.resmgr.lang.get(flag)
        if flag_config:
            return flag_config["name"]
        return flag

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "res_permission_items", "#permission_description")
    def get_res_flag_description(self, index):
        flag = self.residence.flags_list[index]
        flag_config = self.resmgr.lang.get(flag)
        if flag_config:
            return flag_config["description"]
        return ""

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "#on_res_permission_toggle_change")
    def on_res_permission_toggle_change(self, args):
        index = args["index"]
        flag = self.residence.flags_list[index]
        state = args["state"]
        self.temp_flags[flag] = state
        return ViewRequest.Refresh

    @ViewBinder.binding_collection(ViewBinder.BF_BindBool, "res_permission_items", "#get_permission_toggle_state")
    def get_permission_toggle_state(self, index):
        flag = self.residence.flags_list[index]
        if self.temp_flags[flag]:
            return True
        return False

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#local_players_size")
    def local_players_size(self):
        return len(self.lpmgr.player_list)

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "local_players", "#local_player_name")
    def get_local_player_name(self, index):
        return self.lpmgr.player_list[index]

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "residence_settings.player_manage_click_player")
    def player_manage_click_player(self, args):
        index = args["#collection_index"]
        name = self.lpmgr.player_list[index]
        self.GetBaseUIControl(PLAYER_MANAGE_EDIT_BOX_PATH).asTextEditBox().SetEditText(name)

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "residence_settings.invite_player")
    def click_invite_player(self, args):
        player_name = self.GetBaseUIControl(PLAYER_MANAGE_EDIT_BOX_PATH).asTextEditBox().GetEditText()
        player_name = player_name.strip()
        if player_name == "":
            return
        if self.module:
            self.module.InvitePlayerToResidenceEvent(self.residence_name, player_name)
        path = args["ButtonPath"]
        self.ButtonCooldown(path[15:])

    def ButtonCooldown(self, path):
        control = self.GetBaseUIControl(path)
        control.SetTouchEnable(False)
        compFactory.CreateGame(clientApi.GetLevelId()).AddTimer(2, control.SetTouchEnable, True)

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#managed_players_size")
    def managed_players_size(self):
        return self.residence.managed_player_size

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "managed_players", "#managed_player_name")
    def get_managed_player_name(self, index):
        return self.residence.members[index]

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "residence_settings.managed_players_set_flag")
    def click_managed_players_set_flag(self, args):
        index = args["#collection_index"]
        name = self.residence.members[index]
        if self.module:
            self.module.TryManagePlayer(self.residence_name, name, "setFlag")

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "residence_settings.managed_players_remove")
    def click_managed_players_remove(self, args):
        index = args["#collection_index"]
        name = self.residence.members[index][index]
        if self.module:
            self.module.TryManagePlayer(self.residence_name, name, "remove")

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "residence_settings.sell_click_player")
    def sell_click_player(self, args):
        index = args["#collection_index"]
        name = self.lpmgr.player_list[index]
        oldname = self.GetBaseUIControl(SELL_EDIT_BOX_PATH).asTextEditBox().GetEditText()
        if oldname != name:
            self.GetBaseUIControl(SELL_EDIT_BOX_PATH).asTextEditBox().SetEditText(name)
            self.sell_confirm = False

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "residence_settings.sell_resident")
    def click_sell_resident(self, args):
        if not self.sell_confirm:
            name = self.GetBaseUIControl(SELL_EDIT_BOX_PATH).asTextEditBox().GetEditText()
            name = name.strip()
            if name != "":
                self.sell_target = name
                self.sell_confirm = True
        elif self.sell_target and self.module:
            self.module.TryTransferResidence(self.residence_name, self.sell_target)

    @ViewBinder.binding(ViewBinder.BF_BindString, "#sell_residence_text")
    def sell_residence_text(self):
        if self.sell_confirm:
            return "确认转让领地给 {}".format(self.sell_target)
        return "转让领地"

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#residence_sell_cancel_visible")
    def residence_sell_cancel_visible(self):
        return self.sell_confirm

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "residence_settings.sell_cancel")
    def click_sell_cancel(self, args):
        self.sell_confirm = False

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "residence_settings.delete_resident")
    def click_delete_resident(self, args):
        text = self.GetBaseUIControl(DELETE_CONFIRM_EDIT_BOX_PATH).asTextEditBox().GetEditText()
        if text == CONFIRM_TEXT:
            if not self.delete_confirm:
                self.delete_confirm = True
            else:
                if self.module:
                    self.module.TryDeleteResidence(self.residence_name)
                self.CancelDelete()
        else:
            self.CancelDelete()

    def CancelDelete(self):
        self.GetBaseUIControl(DELETE_CONFIRM_EDIT_BOX_PATH).asTextEditBox().SetEditText("")
        self.delete_confirm = False

    @ViewBinder.binding(ViewBinder.BF_BindString, "#delete_residence_text")
    def delete_residence_text(self):
        if self.delete_confirm:
            return "确认删除领地"
        return "删除领地"

    @ViewBinder.binding(ViewBinder.BF_BindString, "#res_delete_title_text")
    def res_delete_title_text(self):
        return self.residence.delete_title_text

    @ViewBinder.binding(ViewBinder.BF_BindString, "#res_delete_info_text")
    def res_delete_info_text(self):
        return self.residence.delete_info_text

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "residence_settings.delete_cancel")
    def click_delete_cancel(self, args):
        self.CancelDelete()

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#popup_size")
    def popup_size(self):
        return len(self.popups)

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "popup_items", "#popup_text")
    def get_popup_text(self, index):
        return self.popups[index]

    def GetPopup(self, *lines):
        control = self.GetBaseUIControl(POPUP_PANEL_PATH)
        control.SetVisible(True)
        control.resetAnimation()
        self.popups = lines
        if self.popup_hide_timer:
            Gamecomp.CancelTimer(self.popup_hide_timer)
        self.popup_hide_timer = Gamecomp.AddTimer(3, self.HidePopup)

    def HidePopup(self):
        control = self.GetBaseUIControl(POPUP_PANEL_PATH)
        control.SetVisible(False)
        control.SetAlpha(1.0)
        self.popup_hide_timer = None

    def ResetFlags(self):
        self.temp_flags = deepcopy(self.residence.flags)
