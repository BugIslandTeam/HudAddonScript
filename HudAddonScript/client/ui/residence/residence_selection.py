# -*- coding: utf-8 -*-

import weakref
import mod.client.extraClientApi as clientApi
from HudAddonScript.config.modConfig import ModName, ClientSystemName
from HudAddonScript.util.common import catch

minecraftEnum = clientApi.GetMinecraftEnum()
compFactory = clientApi.GetEngineCompFactory()
engineName = clientApi.GetEngineNamespace()
engineSystem = clientApi.GetEngineSystemName()
ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
ScreenNode = clientApi.GetScreenNodeCls()
BASEPATH = "/variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel"
TOTAL_PATH = BASEPATH + "/content"
CONFIRM_BUTTON_PATH = BASEPATH + "/content/hud_button_panel/bottom_panel/confirm/button"
RESET_BUTTON_PATH = BASEPATH + "/content/hud_button_panel/bottom_panel/reset/button"
CANCEL_BUTTON_PATH = BASEPATH + "/content/hud_button_panel/bottom_panel/cancel/button"
TOTAL_SIZE_LABEL_PATH = BASEPATH + "/content/hud_button_panel/center_panel/total/label"
LOC1_X_REDUCE_BUTTON_PATH = BASEPATH + "/content/hud_button_panel/selection_panel/point_selection_mode/selection/loc1/x/reduce"
LOC1_X_PLUS_BUTTON_PATH = BASEPATH + "/content/hud_button_panel/selection_panel/point_selection_mode/selection/loc1/x/plus"
LOC1_Y_REDUCE_BUTTON_PATH = BASEPATH + "/content/hud_button_panel/selection_panel/point_selection_mode/selection/loc1/y/reduce"
LOC1_Y_PLUS_BUTTON_PATH = BASEPATH + "/content/hud_button_panel/selection_panel/point_selection_mode/selection/loc1/y/plus"
LOC1_Z_REDUCE_BUTTON_PATH = BASEPATH + "/content/hud_button_panel/selection_panel/point_selection_mode/selection/loc1/z/reduce"
LOC1_Z_PLUS_BUTTON_PATH = BASEPATH + "/content/hud_button_panel/selection_panel/point_selection_mode/selection/loc1/z/plus"
LOC2_X_REDUCE_BUTTON_PATH = BASEPATH + "/content/hud_button_panel/selection_panel/point_selection_mode/selection/loc2/x/reduce"
LOC2_X_PLUS_BUTTON_PATH = BASEPATH + "/content/hud_button_panel/selection_panel/point_selection_mode/selection/loc2/x/plus"
LOC2_Y_REDUCE_BUTTON_PATH = BASEPATH + "/content/hud_button_panel/selection_panel/point_selection_mode/selection/loc2/y/reduce"
LOC2_Y_PLUS_BUTTON_PATH = BASEPATH + "/content/hud_button_panel/selection_panel/point_selection_mode/selection/loc2/y/plus"
LOC2_Z_REDUCE_BUTTON_PATH = BASEPATH + "/content/hud_button_panel/selection_panel/point_selection_mode/selection/loc2/z/reduce"
LOC2_Z_PLUS_BUTTON_PATH = BASEPATH + "/content/hud_button_panel/selection_panel/point_selection_mode/selection/loc2/z/plus"
TOTAL_X_REDUCE_BUTTON_PATH = BASEPATH + "/content/hud_button_panel/selection_panel/size_selection_mode/selection/loc1/x/reduce"
TOTAL_X_PLUS_BUTTON_PATH = BASEPATH + "/content/hud_button_panel/selection_panel/size_selection_mode/selection/loc1/x/plus"
TOTAL_Y_REDUCE_BUTTON_PATH = BASEPATH + "/content/hud_button_panel/selection_panel/size_selection_mode/selection/loc1/y/reduce"
TOTAL_Y_PLUS_BUTTON_PATH = BASEPATH + "/content/hud_button_panel/selection_panel/size_selection_mode/selection/loc1/y/plus"
TOTAL_Z_REDUCE_BUTTON_PATH = BASEPATH + "/content/hud_button_panel/selection_panel/size_selection_mode/selection/loc1/z/reduce"
TOTAL_Z_PLUS_BUTTON_PATH = BASEPATH + "/content/hud_button_panel/selection_panel/size_selection_mode/selection/loc1/z/plus"

class residence_selection(ScreenNode):
    module = None
    @catch
    def __init__(self, namespace, name, param):
        super(residence_selection, self).__init__(namespace, name, param)
        self.module = None
        self.ishiding = False
        self.state = False
        self.loc1 = [0, 0, 0]
        self.loc2 = [0, 0, 0]
        self.touching_down = False
        self.touching_button = {}
        self.ticking = 0
        if param and isinstance(param, dict) and "module" in param:
            module = param["module"]
            if isinstance(module, weakref.ProxyTypes):
                self.module = module
            else:
                self.module = weakref.proxy(param["module"])
        if not self.module:
            system = clientApi.GetSystem(ModName, ClientSystemName)
            if system:
                module = getattr(system, "RegionShow") if hasattr(system, "RegionShow") else None
                self.module = weakref.proxy(module)

    @property
    def center(self):
        return list((int((x1 + x2) / 2.0) for (x1, x2) in zip(self.loc1, self.loc2)))

    @property
    def res_size(self):
        return list(((abs(x1 - x2) + 1) for (x1, x2) in zip(self.loc1, self.loc2)))

    @catch
    def Create(self):
        self.SetContentVisible()
        self.AddButtonUpTouchEventHandler(LOC1_X_REDUCE_BUTTON_PATH, touchdown=self.touch_down_axis, touchup=self.touch_up_axis, touchcancel=self.touch_cancel_axis, touchmoveout=self.touch_cancel_axis, loc="loc1", axis=0, multiplier=-1)
        self.AddButtonUpTouchEventHandler(LOC1_X_PLUS_BUTTON_PATH, touchdown=self.touch_down_axis, touchup=self.touch_up_axis, touchcancel=self.touch_cancel_axis, touchmoveout=self.touch_cancel_axis, loc="loc1", axis=0, multiplier=1)
        self.AddButtonUpTouchEventHandler(LOC1_Y_REDUCE_BUTTON_PATH, touchdown=self.touch_down_axis, touchup=self.touch_up_axis, touchcancel=self.touch_cancel_axis, touchmoveout=self.touch_cancel_axis, loc="loc1", axis=1, multiplier=-1)
        self.AddButtonUpTouchEventHandler(LOC1_Y_PLUS_BUTTON_PATH, touchdown=self.touch_down_axis, touchup=self.touch_up_axis, touchcancel=self.touch_cancel_axis, touchmoveout=self.touch_cancel_axis, loc="loc1", axis=1, multiplier=1)
        self.AddButtonUpTouchEventHandler(LOC1_Z_REDUCE_BUTTON_PATH, touchdown=self.touch_down_axis, touchup=self.touch_up_axis, touchcancel=self.touch_cancel_axis, touchmoveout=self.touch_cancel_axis, loc="loc1", axis=2, multiplier=-1)
        self.AddButtonUpTouchEventHandler(LOC1_Z_PLUS_BUTTON_PATH, touchdown=self.touch_down_axis, touchup=self.touch_up_axis, touchcancel=self.touch_cancel_axis, touchmoveout=self.touch_cancel_axis, loc="loc1", axis=2, multiplier=1)
        self.AddButtonUpTouchEventHandler(LOC2_X_REDUCE_BUTTON_PATH, touchdown=self.touch_down_axis, touchup=self.touch_up_axis, touchcancel=self.touch_cancel_axis, touchmoveout=self.touch_cancel_axis, loc="loc2", axis=0, multiplier=-1)
        self.AddButtonUpTouchEventHandler(LOC2_X_PLUS_BUTTON_PATH, touchdown=self.touch_down_axis, touchup=self.touch_up_axis, touchcancel=self.touch_cancel_axis, touchmoveout=self.touch_cancel_axis, loc="loc2", axis=0, multiplier=1)
        self.AddButtonUpTouchEventHandler(LOC2_Y_REDUCE_BUTTON_PATH, touchdown=self.touch_down_axis, touchup=self.touch_up_axis, touchcancel=self.touch_cancel_axis, touchmoveout=self.touch_cancel_axis, loc="loc2", axis=1, multiplier=-1)
        self.AddButtonUpTouchEventHandler(LOC2_Y_PLUS_BUTTON_PATH, touchdown=self.touch_down_axis, touchup=self.touch_up_axis, touchcancel=self.touch_cancel_axis, touchmoveout=self.touch_cancel_axis, loc="loc2", axis=1, multiplier=1)
        self.AddButtonUpTouchEventHandler(LOC2_Z_REDUCE_BUTTON_PATH, touchdown=self.touch_down_axis, touchup=self.touch_up_axis, touchcancel=self.touch_cancel_axis, touchmoveout=self.touch_cancel_axis, loc="loc2", axis=2, multiplier=-1)
        self.AddButtonUpTouchEventHandler(LOC2_Z_PLUS_BUTTON_PATH, touchdown=self.touch_down_axis, touchup=self.touch_up_axis, touchcancel=self.touch_cancel_axis, touchmoveout=self.touch_cancel_axis, loc="loc2", axis=2, multiplier=1)
        self.AddButtonUpTouchEventHandler(TOTAL_X_REDUCE_BUTTON_PATH, touchdown=self.touch_down_axis, touchup=self.touch_up_axis, touchcancel=self.touch_cancel_axis, touchmoveout=self.touch_cancel_axis, loc="center", axis=0, multiplier=-1)
        self.AddButtonUpTouchEventHandler(TOTAL_X_PLUS_BUTTON_PATH, touchdown=self.touch_down_axis, touchup=self.touch_up_axis, touchcancel=self.touch_cancel_axis, touchmoveout=self.touch_cancel_axis, loc="center", axis=0, multiplier=1)
        self.AddButtonUpTouchEventHandler(TOTAL_Y_REDUCE_BUTTON_PATH, touchdown=self.touch_down_axis, touchup=self.touch_up_axis, touchcancel=self.touch_cancel_axis, touchmoveout=self.touch_cancel_axis, loc="center", axis=1, multiplier=-1)
        self.AddButtonUpTouchEventHandler(TOTAL_Y_PLUS_BUTTON_PATH, touchdown=self.touch_down_axis, touchup=self.touch_up_axis, touchcancel=self.touch_cancel_axis, touchmoveout=self.touch_cancel_axis, loc="center", axis=1, multiplier=1)
        self.AddButtonUpTouchEventHandler(TOTAL_Z_REDUCE_BUTTON_PATH, touchdown=self.touch_down_axis, touchup=self.touch_up_axis, touchcancel=self.touch_cancel_axis, touchmoveout=self.touch_cancel_axis, loc="center", axis=2, multiplier=-1)
        self.AddButtonUpTouchEventHandler(TOTAL_Z_PLUS_BUTTON_PATH, touchdown=self.touch_down_axis, touchup=self.touch_up_axis, touchcancel=self.touch_cancel_axis, touchmoveout=self.touch_cancel_axis, loc="center", axis=2, multiplier=1)
        self.AddButtonUpTouchEventHandler(CONFIRM_BUTTON_PATH, touchup=self.click_confirm)
        self.AddButtonUpTouchEventHandler(CANCEL_BUTTON_PATH, touchup=self.click_cancel)
        self.AddButtonUpTouchEventHandler(RESET_BUTTON_PATH, touchup=self.click_reset)

    def SetContentVisible(self, visible=False):
        self.GetBaseUIControl(TOTAL_PATH).SetVisible(visible)
        self.ishiding = not visible

    def click_confirm(self, args):
        if self.module:
            self.module.TryToCreateRedisent(self.loc1, self.loc2)

    def click_reset(self, args):
        if self.module:
            self.module.InitAresidence()

    def click_cancel(self, args=None):
        self.SetContentVisible()
        if self.module:
            self.module.CancelSelection()

    def AddButtonUpTouchEventHandler(self, path, touchdown=None, touchup=None, touchcancel=None, touchmoveout=None, **kwargs):
        buttonUIControl = self.GetBaseUIControl(path).asButton()
        param = {"isSwallow": True}
        param.update(kwargs)
        buttonUIControl.AddTouchEventParams(param)
        if touchdown:
            buttonUIControl.SetButtonTouchDownCallback(touchdown)
        if touchup:
            buttonUIControl.SetButtonTouchUpCallback(touchup)
        if touchcancel:
            buttonUIControl.SetButtonTouchCancelCallback(touchcancel)
        if touchmoveout:
            buttonUIControl.SetButtonTouchMoveOutCallback(touchmoveout)

    def Update(self):
        if self.touching_button:
            for key in self.touching_button:
                newtick = self.touching_button[key]["ticking"] + 1
                self.touching_button[key]["ticking"] = newtick
                if newtick < 20:
                    return
                if 40 >= newtick >= 20:
                    if (newtick % 10) == 0:
                        self.AddLocNum(key)
                    continue
                elif 60 >= newtick > 40:
                    if (newtick % 5) == 0:
                        self.AddLocNum(key)
                    continue
                elif 150 >= newtick > 60:
                    if (newtick % 2) == 0:
                        self.AddLocNum(key)
                    continue
                elif newtick > 150:
                    self.AddLocNum(key)

    def touch_down_axis(self, args):
        self.touching_button[args["ButtonPath"]] = {"event": args["AddTouchEventParams"], "ticking": 0}

    def touch_cancel_axis(self, args):
        if args["ButtonPath"] in self.touching_button:
            self.touching_button.pop(args["ButtonPath"])

    def AddLocNum(self, key=None):
        if key and key in self.touching_button:
            self.AddLocNumWithKey(**self.touching_button[key]["event"])
        elif self.touching_button:
            for key in self.touching_button:
                self.AddLocNumWithKey(**self.touching_button[key]["event"])

    def AddLocNumWithKey(self, loc="loc1", axis=0, multiplier=1, **kwargs):
        if loc == "center":
            if axis == 1 and self.module:
                if not (self.module.limitY[1] >= (self.loc1[axis] + multiplier) >= self.module.limitY[0]) or not (self.module.limitY[1] >= (self.loc2[axis] + multiplier) >= self.module.limitY[0]):
                    return
            self.loc1[axis] += multiplier
            self.loc2[axis] += multiplier
            self.RefreshSxfs()
            return
        if loc == "loc1":
            point = self.loc1
            another = self.loc2
        else:
            point = self.loc2
            another = self.loc1
        newvalue = point[axis] + multiplier
        if self.module and self.module.limit["max"][axis] >= (abs(another[axis] - newvalue) + 1) >= self.module.limit["min"][axis]:
            if axis == 1:
                if not (self.module.limitY[1] >= newvalue >= self.module.limitY[0]):
                    return
            point[axis] = newvalue
            self.Change_Size()
            self.RefreshSxfs()

    def RefreshSxfs(self):
        if self.module:
            self.module.RefreshSxfs(self.loc1, self.loc2)

    def Change_Size(self):
        total = "总大小: {} x {} x {}".format(*self.res_size)
        label = self.GetBaseUIControl(TOTAL_SIZE_LABEL_PATH).asLabel()
        label.SetText(total)

    def touch_up_axis(self, args):
        if args["ButtonPath"] in self.touching_button:
            self.touching_button.pop(args["ButtonPath"])
        event = args["AddTouchEventParams"]
        self.AddLocNumWithKey(**event)

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "on_locker_change")
    def on_locker_change(self, args):
        self.state = args["state"]
