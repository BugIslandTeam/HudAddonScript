# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi

ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
ScreenNode = clientApi.GetScreenNodeCls()
BASEPATH = "/variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel"
BASEPANEL_PATH = BASEPATH + "/bg"
INFO_STACK_PANEL_PATH = BASEPANEL_PATH + "/infos"
SAMPLE_LINE_PATH = INFO_STACK_PANEL_PATH + "/line1"
POSITION_TABLE = {
    "左下": "bottom_left",
    "左中": "left_middle",
    "左上": "top_left",
    "右上": "top_right",
    "右中": "right_middle",
    "右下": "bottom_right"
    }

class sound_scroll_info(ScreenNode):
    def __init__(self, namespace, name, param):
        ScreenNode.__init__(self, namespace, name, param)
        self.levelId = clientApi.GetLevelId()
        self.pool = []
        self.poolstate = {}
        self.lastchangelen = -1
        self.basePanelShowState = True
        self.BasePanelControl = None

    def Create(self):
        self.BasePanelControl = self.GetBaseUIControl(BASEPANEL_PATH)
        self.ChangeBasePanelVisible(False)

    def getlinefromPool(self, index):
        pool_len = len(self.pool)
        if pool_len < 1:
            self.pool.append("line1")
            self.poolstate["line1"] = True
            pool_len = 1
        if index >= pool_len:
            for i in xrange((index - pool_len) + 1):
                line = "line%s" % (pool_len + i + 1)
                self.Clone(SAMPLE_LINE_PATH, INFO_STACK_PANEL_PATH, line)
                control = self.GetBaseUIControl(INFO_STACK_PANEL_PATH + "/" + line)
                if control:
                    control.SetFullPosition("y", {"absoluteValue": (pool_len + i) * 16})
                self.pool.append(line)
                self.poolstate[line] = True
            self.UpdateScreen()
        return self.pool[index]

    def ChangeBasePanelVisible(self, visible):
        self.BasePanelControl.SetVisible(visible)
        self.basePanelShowState = visible

    def render(self, changeEntries, hide=False):
        if hide:
            if self.basePanelShowState:
                self.ChangeBasePanelVisible(False)
            return
        change_len = len(changeEntries)
        if change_len > 0:
            if not self.basePanelShowState:
                self.ChangeBasePanelVisible(True)
            self.hide_oversize_lines(change_len)
            for index in xrange(change_len):
                line = self.getlinefromPool(index)
                self.show(line)
                info = changeEntries[index]
                self.showTextInfo(line, info)
        elif self.basePanelShowState:
            self.ChangeBasePanelVisible(False)

    def hide_oversize_lines(self, change_len):
        pool_len = len(self.pool)
        if change_len != self.lastchangelen and change_len < pool_len:
            self.lastchangelen = change_len
            for index in xrange(change_len, pool_len):
                self.hide(self.pool[index])

    def hide(self, line):
        if self.poolstate[line]:
            path = INFO_STACK_PANEL_PATH + "/" + line
            self.GetBaseUIControl(path).SetVisible(False)
            self.poolstate[line] = False

    def show(self, line):
        if not self.poolstate[line]:
            path = INFO_STACK_PANEL_PATH + "/" + line
            self.GetBaseUIControl(path).SetVisible(True)
            self.poolstate[line] = True

    def showTextInfo(self, line, info):
        path = INFO_STACK_PANEL_PATH + ("/%s/message" % line)
        control = self.GetBaseUIControl(path)
        if control:
            labelControl = control.asLabel()
            labelControl.SetText(info.gettext())
            labelControl.SetAlpha(info.alpha)
