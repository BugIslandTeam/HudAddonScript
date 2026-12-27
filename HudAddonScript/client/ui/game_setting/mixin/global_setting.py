# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from HudAddonScript.client.settings.game_setting import GlobalSetting

ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
class GlobalSettingMixin:
    global_setting = GlobalSetting()
    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "cross_hair_toggle")
    def on_cross_hair_toggle_change(self, args):
        state = args["state"]
        self.global_setting.cross_hair = state
        return ViewRequest.Refresh

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#cross_hair_toggle_state")
    def get_cross_hair_toggle_state(self):
        return self.global_setting.cross_hair

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "persective_helper_toggle")
    def on_persective_helper_toggle_change(self, args):
        state = args["state"]
        self.global_setting.persective_helper = state
        return ViewRequest.Refresh

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "sprint_helper_toggle")
    def on_sprint_helper_toggle_change(self, args):
        state = args["state"]
        self.global_setting.sprint_helper = state
        if not state:
            clientApi.HideWalkGui(False)
        else:
            clientApi.HideWalkGui(True)
        return ViewRequest.Refresh

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "client_use_toggle")
    def on_client_use_toggle_change(self, args):
        state = args["state"]
        self.global_setting.client_use = state
        return ViewRequest.Refresh

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#client_use_toggle_state")
    def get_client_use_toggle_state(self):
        return self.global_setting.client_use

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#persective_helper_toggle_state")
    def get_persective_helper_toggle_state(self):
        return self.global_setting.persective_helper

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#sprint_helper_toggle_state")
    def get_sprint_helper_toggle_state(self):
        return self.global_setting.sprint_helper

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "fps_display_toggle")
    def on_fps_display_toggle_change(self, args):
        state = args["state"]
        self.global_setting.fps_display = state
        return ViewRequest.Refresh

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#fps_display_toggle_state")
    def get_fps_display_toggle_state(self):
        return self.global_setting.fps_display

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "speed_display_toggle")
    def on_speed_display_toggle_change(self, args):
        state = args["state"]
        self.global_setting.speed_display = state
        return ViewRequest.Refresh

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#speed_display_toggle_state")
    def get_speed_display_toggle_state(self):
        return self.global_setting.speed_display

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "chat_display_toggle")
    def on_chat_display_toggle_change(self, args):
        state = args["state"]
        self.global_setting.chat_display = state
        return ViewRequest.Refresh

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#chat_display_toggle_state")
    def get_chat_display_toggle_state(self):
        return self.global_setting.chat_display

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "hud_item_info_display_toggle")
    def on_hud_item_info_display_toggle_change(self, args):
        state = args["state"]
        self.global_setting.hud_item_info_display = state
        return ViewRequest.Refresh

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#hud_item_info_display_toggle_state")
    def get_hud_item_info_display_toggle_state(self):
        return self.global_setting.hud_item_info_display
