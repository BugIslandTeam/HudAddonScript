# -*- coding: utf-8 -*-

import re
import mod.client.extraClientApi as clientApi
from HudAddonScript.util.common import catch

compFactory = clientApi.GetEngineCompFactory()
Gamecomp = compFactory.CreateGame(clientApi.GetLevelId())
ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
ScreenNode = clientApi.GetScreenNodeCls()
BASEPATH = "/variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel"
LABEL_BASE_PATH = BASEPATH + "/root_panel/top_panel/text_panels"
TIP_LABEL_PATH = BASEPATH + "/root_panel/top_panel/vaild_tip/text"
NAME_PARRTEN = re.compile(u"[^a-zA-Z0-9_⺀-⻿⼀-⿟\u3000-〿㇀-㇯㈀-㋿㌀-㏿㐀-䶿䷀-䷿一-龿豈-﫿︰-﹏＀-￯]")

class create_residence(ScreenNode):
    @catch
    def __init__(self, namespace, name, param):
        super(create_residence, self).__init__(namespace, name, param)
        self.loc1 = None
        self.loc2 = None
        self.callback = None
        self.price = 0.0
        self.name = ""
        self._tip_timer = None
        if param and isinstance(param, dict):
            self.loc1 = param.get("loc1")
            self.loc2 = param.get("loc2")
            self.price = param.get("price", 0.0)
            self.callback = param.get("callback")

    @catch
    def Create(self):
        if self.loc1 is None or self.loc2 is None or self.callback is None:
            clientApi.PopScreen()
            return
        text = "起始点 {}, {}, {}\n".format(*self.loc1)
        self.GetBaseUIControl(LABEL_BASE_PATH + "/text_panel1/text").asLabel().SetText(text)
        text = "终止点 {}, {}, {}\n".format(*self.loc2)
        self.GetBaseUIControl(LABEL_BASE_PATH + "/text_panel2/text").asLabel().SetText(text)
        size = list(((abs(x1 - x2) + 1) for (x1, x2) in zip(self.loc1, self.loc2)))
        size = (size[0] * size[1]) * size[2]
        text = "总大小§e§l{}§r, 预计花费: §c§l{:.2f}§r".format(size, size * self.price)
        self.GetBaseUIControl(LABEL_BASE_PATH + "/text_panel3/text").asLabel().SetText(text)

    @ViewBinder.binding(ViewBinder.BF_EditChanged | ViewBinder.BF_EditFinished, "create_residence.text_box_change")
    def on_text_box_change(self, args):
        text = args["Text"]
        text = NAME_PARRTEN.sub(u"", text.decode("utf8")).encode("utf8")
        self.name = text
        Finish = args["Finish"]
        Mode = args["Mode"]
        if Finish and Mode == "Finished":
            result = Gamecomp.CheckNameValid(self.name)
            if not result:
                self.ShowTip()
        return ViewRequest.Nothing

    def ShowTip(self, message="名称不合法", new_timer=True):
        self.GetBaseUIControl(TIP_LABEL_PATH).asLabel().SetText(message)
        if new_timer:
            if self._tip_timer:
                Gamecomp.CancelTimer(self._tip_timer)
            self._tip_timer = Gamecomp.AddTimer(2, self.ShowTip, message="", new_timer=False)

    @ViewBinder.binding(ViewBinder.BF_BindString, "#get_text_box_value")
    def get_text_box_value(self):
        return self.name

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "create_residence.confirm")
    def click_confirm(self, args):
        result = Gamecomp.CheckNameValid(self.name)
        if result:
            if self.callback:
                self.callback(self.name, self.loc1, self.loc2)
            clientApi.PopScreen()
        else:
            self.ShowTip()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "create_residence.close")
    def cilckclose(self, args):
        clientApi.PopScreen()
