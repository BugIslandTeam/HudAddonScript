# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from HudAddonScript.client.settings.report_track import ReportTrackSetting

ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
ScreenNode = clientApi.GetScreenNodeCls()
compFactory = clientApi.GetEngineCompFactory()
BASEPATH = "/variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel"
START_TRACK_BUTTON_PATH = BASEPATH + "/start_track"
HANDLER_TRACKED_BUTTON_PATH = BASEPATH + "/handler_tracked"

class report_track_hud(ScreenNode):
    def __init__(self, namespace, name, param):
        ScreenNode.__init__(self, namespace, name, param)
        self.module = None
        self.setting = ReportTrackSetting()
        if isinstance(param, dict) and "module" in param:
            self.module = param["module"]

    def AddButtonTouchUpCallback(self, path, callback, **kwargs):
        control = self.GetBaseUIControl(path)
        if control:
            button = control.asButton()
            params = {"isSwallow": True}
            params.update(kwargs)
            button.AddTouchEventParams(params)
            button.SetButtonTouchUpCallback(callback)

    def Create(self):
        self.AddButtonTouchUpCallback(START_TRACK_BUTTON_PATH, self.click_up_start_track)
        self.AddButtonTouchUpCallback(HANDLER_TRACKED_BUTTON_PATH, self.click_up_handler_tracked)

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#start_track_visible")
    def get_start_track_visible(self):
        return self.setting.start_track

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#handler_tracked_visible")
    def get_handler_tracked_visible(self):
        return self.setting.handler_tracked

    @ViewBinder.binding(ViewBinder.BF_BindString, "#tracked_name")
    def get_tracked_name(self):
        return self.setting.tracked_player_name

    def click_up_start_track(self, args):
        if self.module:
            self.module.ReportOpenEvent()

    def click_up_handler_tracked(self, args):
        if self.module:
            self.module.ReportBtnTarckPlayerClickEvent()
