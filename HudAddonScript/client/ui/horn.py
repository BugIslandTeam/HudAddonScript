# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from HudAddonScript.client.manager.gamehud import GameHudManager

compFactory = clientApi.GetEngineCompFactory()
gameComp = compFactory.CreateGame(clientApi.GetLevelId())
playerViewComp = compFactory.CreatePlayerView(clientApi.GetLevelId())
ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
ScreenNode = clientApi.GetScreenNodeCls()
BASEPATH = "/variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel"
HORNBASEPATH = BASEPATH + "/horns"

class horn(ScreenNode):
    def __init__(self, namespace, name, param):
        super(horn, self).__init__(namespace, name, param)
        self.module = None
        self.gamehud_manager = GameHudManager()
        self.timer = None
        if param and isinstance(param, dict):
            self.module = param.get("module")

    def Create(self):
        self.UpdatePosition()

    def UpdatePosition(self):
        position = 0.07
        if playerViewComp.GetUIProfile() == 1 and self.gamehud_manager.visible:
            position = 0.14
        baseControl = self.GetBaseUIControl(HORNBASEPATH)
        if baseControl:
            baseControl.SetFullPosition("y", {"followType": "parent", "relativeValue": position, "absoluteValue": 0})

    def Play(self, item, fast=False):
        message = item["message"]
        anim = item["type"]
        duration = item["duration"] if not fast else item["min_duration"]
        texture = item.get("icon", "textures/ui/barely_visible_creeper")
        background = item.get("background", "textures/ui/effect_background")
        baseControl = self.GetBaseUIControl(HORNBASEPATH)
        hornControl = self.CreateChildControl("horn.{}".format(anim), "horning", baseControl, False)
        if not hornControl:
            hornControl = baseControl.GetChildByName("horning")
        if hornControl:
            control = hornControl.GetChildByPath("/icon_panel/icon")
            if control:
                control.asImage().SetSprite(texture)
            control = hornControl.GetChildByPath("/text_panel/label/bg")
            if control:
                control.asImage().SetSprite(background)
            control = hornControl.GetChildByPath("/text_panel/label")
            if control:
                control.asLabel().SetText(message)
        self.UpdateScreen()
        self.timer = gameComp.AddTimer(duration, self.AskNext, hornControl)

    def AskNext(self, hornControl):
        self.timer = None
        if hornControl:
            self.RemoveChildControl(hornControl)
        if self.module:
            self.module.PlayNext()

    def Destroy(self):
        if self.timer:
            gameComp.CancelTimer(self.timer)
            self.timer = None
