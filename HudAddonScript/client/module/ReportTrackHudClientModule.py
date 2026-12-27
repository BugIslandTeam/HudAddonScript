# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from .BaseClientModule import BaseClientModule
from ..settings.report_track import ReportTrackSetting
from ...config.modConfig import ModName, RootDir

compFactory = clientApi.GetEngineCompFactory()
engineName = clientApi.GetEngineNamespace()
engineSystem = clientApi.GetEngineSystemName()
class ReportTrackHudClientModule(BaseClientModule):
    def __init__(self, system):
        super(ReportTrackHudClientModule, self).__init__(system)
        self.setting = ReportTrackSetting()
        self.node = None
        self.onRegister()

    def onRegister(self):
        self.listen("UiInitFinished", self.OnInitFinished)
        self.listen("UnLoadClientAddonScriptsBefore", self.Cleaning)
        self.ListenForEvent("Report", "ReportServerSystem", "ReportShowHudEvent", self, self.OpenReportHud)
        self.ListenForEvent("Report", "ReportServerSystem", "ReportTarckedPlayerEvent", self, self.ShowTrackedList)
        self.ListenForEvent("Report", "ReportServerSystem", "ReportHudCloseEvent", self, self.HideOpenBtn)
        self.ListenForEvent("Report", "ReportServerSystem", "ReportPunishBtnCloseEvent", self, self.HideTrackedBtn)

    def OnInitFinished(self, event=None):
        clientApi.RegisterUI(ModName, "report_track_hud", RootDir + ".client.ui.report_track_hud.report_track_hud", "report_track_hud.report_track_hud_screen")
        self.InitNode(force=True)

    def InitNode(self, force=False):
        if self.setting.start_track or self.setting.handler_tracked:
            if force:
                self.node = clientApi.CreateUI(ModName, "report_track_hud", {"isHud": 1, "module": self})
            elif not self.node:
                self.node = clientApi.CreateUI(ModName, "report_track_hud", {"isHud": 1, "module": self})
            self.node.UpdateScreen()

    def Cleaning(self, event=None):
        if self.node:
            self.node.SetRemove()
            self.node = None
        self.setting.reset()

    def HideOpenBtn(self, event=None):
        self.setting.start_track = False
        if self.node:
            self.node.UpdateScreen()

    def HideTrackedBtn(self, event=None):
        self.setting.handler_tracked = False
        if self.node:
            self.node.UpdateScreen()

    def OpenReportHud(self, event):
        if "type" in event:
            track_type = event["type"]
            self.setting.track_type = track_type
        self.setting.start_track = True
        self.InitNode()

    def ShowTrackedList(self, event):
        if "player" in event:
            player = event["player"]
            index = player["index"]
            name = player["name"]
            self.setting.handler_tracked = True
            self.setting.tracked_player_index = str(index)
            self.setting.tracked_player_name = str(name)
        self.InitNode()

    def ReportOpenEvent(self):
        if self.setting.track_type is not None:
            data = {"type": self.setting.track_type}
        else:
            data = {}
        self.NotifyToServer("ReportOpenEvent", data)

    def ReportBtnTarckPlayerClickEvent(self):
        if self.setting.handler_tracked and self.setting.tracked_player_index != "-":
            self.NotifyToServer("ReportBtnTarckPlayerClickEvent", {"index": self.setting.tracked_player_index, "name": self.setting.tracked_player_name})
