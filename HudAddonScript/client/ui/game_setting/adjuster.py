# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from HudAddonScript.client.settings.game_setting import GlobalPosition
from HudAddonScript.util.common import catch

compFactory = clientApi.GetEngineCompFactory()
ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
ScreenNode = clientApi.GetScreenNodeCls()
actorMotionComp = compFactory.CreateActorMotion(clientApi.GetLevelId())
BASEPATH = "/variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel"
INPUT_PANEL_PATH = BASEPATH + "/input_panel"
INFO_PATH_MAP = {
    "persective_helper": BASEPATH + "/adjuster_main_panels/change_perspective",
    "chat_display": BASEPATH + "/adjuster_main_panels/chat_display",
    "sprint_helper": BASEPATH + "/adjuster_main_panels/change_sprint",
    "client_use": BASEPATH + "/adjuster_main_panels/client_use",
    "extra_hud_info": BASEPATH + "/adjuster_main_panels/info_panel",
    "hud_item_info": BASEPATH + "/adjuster_main_panels/hud_item_info_panel"
    }

class game_helper_adjuster(ScreenNode):
    screen_name = None
    SLICENUM = 0

    global_position = GlobalPosition()
    @catch
    def __init__(self, namespace, name, param):
        super(game_helper_adjuster, self).__init__(namespace, name, param)
        self.module = None
        self.InputPanelUIControl = None
        self._changed_position = {}
        if param and isinstance(param, dict):
            self.module = param.get("module")

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.close_node")
    def close_node(self, args=None):
        clientApi.PopScreen()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.click_save_button")
    def click_save_button(self, args=None):
        self.global_position.update_config(self._changed_position)
        clientApi.PopScreen()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.click_reset_button")
    def click_reset_button(self, args=None):
        self._changed_position = dict(((k, v) for (k, v) in GlobalPosition.__dict__.items() if not k.startswith("_")))
        self.initGlobalPosition(self._changed_position)

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.click_back_button")
    def click_back_button(self, args=None):
        clientApi.PopScreen()

    def Create(self):
        control = self.GetBaseUIControl(INPUT_PANEL_PATH).asInputPanel()
        self.InputPanelUIControl = control.__class__
        self.SLICENUM = len(self.screen_name.split(".")[1])
        self.loadAsDefault()
        self.initGlobalPosition()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.pressed_selection")
    def click_pressed_selection(self, args):
        ButtonPath = args["ButtonPath"]
        if ButtonPath.startswith("game_helper_adjuster_screen"):
            ButtonPath = ButtonPath[27:]
        self.PosConfirm(ButtonPath)

    def loadAsDefault(self):
        for key in INFO_PATH_MAP:
            path = INFO_PATH_MAP[key]
            control = self.GetBaseUIControl(path)
            if control:
                pos = control.GetPosition()
                if hasattr(GlobalPosition, key):
                    setattr(GlobalPosition, key, pos)
                control.SetAnchorFrom("top_left")
                control.SetAnchorTo("top_left")
                control.SetFullPosition("x", {"absoluteValue": pos[0]})
                control.SetFullPosition("y", {"absoluteValue": pos[1]})

    def initGlobalPosition(self, config=None):
        for key in INFO_PATH_MAP:
            path = INFO_PATH_MAP[key]
            if config is None:
                if key in self.global_position.__dict__:
                    self.SetPos(path, getattr(self.global_position, key))
                continue
            if key in config:
                self.SetPos(path, config[key])

    def SetPos(self, path, pos):
        control = self.GetBaseUIControl(path)
        if control:
            if self.InputPanelUIControl:
                self.InputPanelUIControl(self, control.mPath).SetOffsetDelta((0, 0))
            control.SetFullPosition("x", {"absoluteValue": pos[0]})
            control.SetFullPosition("y", {"absoluteValue": pos[1]})

    def GetPos(self, path):
        control = self.GetBaseUIControl(path)
        return control.GetPosition()

    def PosConfirm(self, path, key=None):
        pos = self.GetPos(path)
        if not key:
            for item in INFO_PATH_MAP:
                if INFO_PATH_MAP[item] == path:
                    key = item
                    break
        if key:
            self._changed_position[key] = pos
