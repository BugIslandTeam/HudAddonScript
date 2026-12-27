# -*- coding: utf-8 -*-

import weakref
import mod.client.extraClientApi as clientApi
from .BaseClientModule import BaseClientModule
from ...config.modConfig import ModName, RootDir
from HudAddonScript.client.manager.residence import ResidenceManager, LocalPlayerManager, Residence

minecraftEnum = clientApi.GetMinecraftEnum()
compFactory = clientApi.GetEngineCompFactory()
engineName = clientApi.GetEngineNamespace()
engineSystem = clientApi.GetEngineSystemName()
GameComp = compFactory.CreateGame(clientApi.GetLevelId())
def get_block_pos(_pos):
    (x, y, z) = ((int(d) if d >= 0 else int(d) - 1) for d in _pos)
    return (x, y, z)


class RegionShow(BaseClientModule):
    node = None
    def __init__(self, system):
        super(RegionShow, self).__init__(system)
        self.mHasDrawResidence = {}
        self.game_comp = compFactory.CreateGame(self.levelId)
        self.rpt = {}
        self.node = None
        self.timer = None
        self.limitY = [-64, 328]
        self.limit = {"min": (5, 5, 5), "max": (32, 32, 32)}
        self.price = 1.0
        self.frame_list = []
        self.collision_intersection = []
        self.resmgr = ResidenceManager()
        self.lpmgr = LocalPlayerManager()
        self.builderswand_effect_list = None
        self.onRegister()

    def onRegister(self):
        self.listen("OnLocalPlayerStopLoading", self.on_login_done)
        self.listen("UiInitFinished", self.onUiInitFinished)
        self.listen("UnLoadClientAddonScriptsBefore", self.Cleaning)
        self.ListenForEvent("Residence", "ResidenceServerSystem", "ResidenceShowBoxEvent", self, self.control)
        self.ListenForEvent("BuildersWand", "BuildersWandServerSystem", "drawLineEvent", self, self.show_builders_wand_box)
        self.ListenForEvent("PocketModerMod", "PocketModerClientSystem", "ServerLoginFinishedEvent", self, self.on_login_done)
        self.ListenForEvent("Residence", "ResidenceServerSystem", "ResidenceCollisionEvent", self, self.ResidenceCollisionEvent)
        self.ListenForEvent("Residence", "ResidenceServerSystem", "ResidenceCreateSuccessEvent", self, self.ResidenceCreateSuccessEvent)
        self.ListenForEvent("Residence", "ResidenceServerSystem", "ResidenceSendPlayerLimitsEvent", self, self.SendPlayerResidenceLimitsEvent)
        self.ListenForEvent("Residence", "ResidenceServerSystem", "StartCreateResidenceEvent", self, self.StartCreateResidenceEvent)
        self.ListenForEvent("Residence", "ResidenceServerSystem", "ResidenceManageGuiOpenEvent", self, self.ResidenceManageGuiOpenEvent)
        self.ListenForEvent("Residence", "ResidenceServerSystem", "ResidenceManageEvent", self, self.GetResidenceDetailEvent)
        self.ListenForEvent("Residence", "ResidenceServerSystem", "ResidenceSendFlagLangEvent", self, self.UpdateFlagLang)
        self.ListenForEvent("Residence", "ResidenceServerSystem", "ResidenceSendPlayerListEvent", self, self.UpdateLocalPlayers)
        self.ListenForEvent("Residence", "ResidenceServerSystem", "ResidencePlayerFlagsEvent", self, self.GetPlayerFlag)
        self.ListenForEvent("Residence", "ResidenceServerSystem", "ResidenceFailedEvent", self, self.PopupMessage)
        self.ListenForEvent("Residence", "ResidenceServerSystem", "ResidenceTransferSuccessEvent", self, self.OnResidenceOwnerChange)
        self.ListenForEvent("Residence", "ResidenceServerSystem", "ResidenceDeleteSuccessEvent", self, self.OnResidenceOwnerChange)

    def Cleaning(self, args=None):
        ui = clientApi.GetUI(ModName, "create_residence")
        if ui:
            ui.SetRemove()
        ui = clientApi.GetUI(ModName, "player_permission_setting")
        if ui:
            ui.SetRemove()
        ui = clientApi.GetUI(ModName, "residence_settings")
        if ui:
            ui.SetRemove()
        ui = clientApi.GetUI(ModName, "residence_manage")
        if ui:
            ui.SetRemove()

    def OnResidenceOwnerChange(self, event):
        ui = clientApi.GetUI(ModName, "residence_settings")
        if ui.residence_name == event["name"]:
            clientApi.PopScreen()

    def PopupMessage(self, event):
        ui = clientApi.GetUI(ModName, "residence_settings")
        if ui:
            ui.GetPopup(*event["failedInfo"])

    def GetPlayerFlag(self, event):
        ui = clientApi.GetUI(ModName, "player_permission_setting")
        if not ui:
            clientApi.PushScreen(ModName, "player_permission_setting", {"module": self, "settings": event})
        elif ui.player_permission.name == event["name"] and ui.player_permission.player == event["player"]:
            ui.UpdateConfig(event)

    def TryChangePlayerFlag(self, name, player, changed):
        self.NotifyToServer("ResidenceFlagChangeEvent", {"name": name, "isPlayer": True, "player": player, "flags": changed})

    def UpdateFlagLang(self, config):
        self.resmgr.lang.update(config)

    def UpdateLocalPlayers(self, config):
        self.lpmgr.update_playerlist(config["playerList"])
        ui = clientApi.GetUI(ModName, "residence_settings")
        if not ui:
            self.CloseGetPlayerTimer()

    def ResidenceManageGuiOpenEvent(self, event):
        owned = event["Owned"]
        self.resmgr.owned = owned
        joined = event["Joined"]
        self.resmgr.joined = joined
        self.resmgr.max_res = event.get("maxRes", 1)
        self.resmgr.is_admin = event.get("isAdmin", False)
        ui = clientApi.GetUI(ModName, "residence_manage")
        if not ui:
            clientApi.PushScreen(ModName, "residence_manage", {"module": self})

    def ResidenceTeleportEvent(self, name):
        self.NotifyToServer("ResidenceTeleportEvent", {"name": name})

    def onUiInitFinished(self, args):
        clientApi.RegisterUI(ModName, "residence_selection", RootDir + ".client.ui.residence.residence_selection.residence_selection", "residence_selection.selection_screen")
        clientApi.RegisterUI(ModName, "create_residence", RootDir + ".client.ui.residence.create_residence.create_residence", "create_residence.create_screen")
        clientApi.RegisterUI(ModName, "residence_settings", RootDir + ".client.ui.residence.residence_settings.residence_settings", "residence_settings.settings_screen")
        clientApi.RegisterUI(ModName, "residence_manage", RootDir + ".client.ui.residence.residence_manage.residence_manage", "residence_manage.manage_screen")
        clientApi.RegisterUI(ModName, "player_permission_setting", RootDir + ".client.ui.residence.player_permission_setting.player_permission_setting", "player_permission_setting.settings_screen")
        ui = clientApi.CreateUI(ModName, "residence_selection", {"isHud": 1, "module": self})
        self.node = weakref.proxy(ui)

    def on_login_done(self, args=None):
        self.clear_effect()
        self.ResidenceCreateSuccessEvent()

    def clear_effect(self):
        self.stop_effect(*self.mHasDrawResidence.keys())

    def show_builders_wand_box(self, event):
        if self.builderswand_effect_list:
            self.remove_builder_wand_effects()
        self.builderswand_effect_list = self.DrawResidenceBox(event["pos1"], event["pos2"], color=event["color"] if "color" in event else (0.0, 1.0, 0.0, 1.0), bgcolor=event.get("bgcolor"))
        compFactory.CreateGame(self.levelId).AddTimer(3.0, self.remove_builder_wand_effects)

    def remove_builder_wand_effects(self):
        if self.builderswand_effect_list:
            self.StopResidenceBox(self.builderswand_effect_list)
            self.builderswand_effect_list = None

    def control(self, args):
        self.show_effect(args)

    def show_effect(self, args):
        if self.mHasDrawResidence:
            self.stop_effect(*self.mHasDrawResidence.keys())
        self.mHasDrawResidence.clear()
        for res_name in args.keys():
            effId = self.DrawResidenceBox(args[res_name]["loc1"], args[res_name]["loc2"], color=(0.0, 0.0, 1.0, 1.0))
            self.mHasDrawResidence[res_name] = effId
            rpt = self.game_comp.AddTimer(args[res_name]["time"], self.rpt_stop_effect, res_name)
            self.rpt[res_name] = rpt

    def stop_effect(self, *res_list):
        for res in res_list:
            if res in self.mHasDrawResidence:
                self.StopResidenceBox(self.mHasDrawResidence.pop(res))
            if res in self.rpt:
                self.game_comp.CancelTimer(self.rpt.pop(res))

    def rpt_stop_effect(self, res_name):
        if res_name in self.mHasDrawResidence:
            self.StopResidenceBox(self.mHasDrawResidence.pop(res_name))

    def TryToCreateRedisent(self, loc1, loc2):
        ui = clientApi.GetUI(ModName, "create_residence")
        if not ui:
            if self.ChectVaild(loc1, loc2):
                clientApi.PushScreen(ModName, "create_residence", {"loc1": loc1, "loc2": loc2, "price": self.price, "callback": self.CreateResidence})
            else:
                compFactory.CreateTextNotifyClient(self.levelId).SetLeftCornerNotify("§c领地范围不合法，请检查领地大小和y轴高度是否超出限制")

    def ChectVaild(self, loc1, loc2):
        if all(((ma >= (abs(x1 - x2) + 1) >= mi) for (x1, x2, mi, ma) in zip(loc1, loc2, self.limit["min"], self.limit["max"]))) and all(((self.limitY[1] >= y >= self.limitY[0]) for y in [loc1[1], loc2[1]])):
            return True
        return False

    def CreateResidence(self, name, loc1, loc2):
        data = {"name": name, "pos1": loc1, "pos2": loc2}
        self.NotifyToServer("ResidenceCreateEvent", data)

    def StartCreateResidenceEvent(self, event=None):
        self.CreateNode()
        if self.node.ishiding:
            self.node.SetContentVisible(True)
        self.InitAresidence()

    def TryGetLocalPlayers(self):
        self.NotifyToServer("ResidenceGetPlayerListEvent", {})

    def OpenGetPlayerTimer(self):
        self.TryGetLocalPlayers()
        if self.timer is None:
            self.timer = GameComp.AddRepeatedTimer(10, self.TryGetLocalPlayers)

    def CloseGetPlayerTimer(self):
        if self.timer:
            GameComp.CancelTimer(self.timer)
            self.timer = None

    def TryToManageOwnedresidence(self, name):
        self.NotifyToServer("ResidenceManageEvent", {"name": name})

    def ResidenceMessageChangeEvent(self, name, enter="no edit", leave="no edit"):
        if enter == leave == "no edit":
            return
        self.NotifyToServer("ResidenceMessageChangeEvent", {"name": name, "enterMessage": enter, "leaveMessage": leave})

    def GetResidenceDetailEvent(self, event):
        ui = clientApi.GetUI(ModName, "residence_settings")
        if not ui:
            clientApi.PushScreen(ModName, "residence_settings", {"residence": Residence(event, price=self.price), "module": self})
        elif ui.residence_owner == event["owner"]:
            ui.UpdateConfig(event)

    def InvitePlayerToResidenceEvent(self, name, player):
        self.NotifyToServer("ResidenceInviteEvent", {"name": name, "player": player})

    def TryManagePlayer(self, name, player, mtype):
        self.NotifyToServer("ResidenceManagerPlayerEvent", {"name": name, "player": player, "type": mtype})

    def TryTransferResidence(self, name, player):
        self.NotifyToServer("ResidenceTransferEvent", {"name": name, "player": player})

    def TryDeleteResidence(self, name):
        self.NotifyToServer("ResidenceDeleteEvent", {"name": name})

    def TryChangeResidenceFlags(self, name, changed):
        self.NotifyToServer("ResidenceFlagChangeEvent", {"name": name, "isPlayer": False, "player": None, "flags": changed})

    def ResidenceCollisionEvent(self, event):
        loc1 = (event["loc1X"], event["loc1Y"], event["loc1Z"])
        loc2 = (event["loc2X"], event["loc2Y"], event["loc2Z"])
        self.collision_intersection.extend(self.DrawResidenceBox(loc1, loc2, color=(1.0, 0.0, 0.0, 1.0)))

    def ResidenceCreateSuccessEvent(self, event=None):
        if self.node:
            self.node.click_cancel()
        else:
            self.CancelSelection()

    def CancelSelection(self):
        if self.collision_intersection:
            self.StopResidenceBox(self.collision_intersection)
            del self.collision_intersection[:]
        self.StopSelection()

    def SendPlayerResidenceLimitsEvent(self, event):
        maxRes = event["maxRes"]
        self.resmgr.max_res = maxRes
        self.limit["min"] = (event["minX"], event["minY"], event["minZ"])
        self.limit["max"] = (event["maxX"], event["maxY"], event["maxZ"])
        self.limitY = [event["yMin"], event["yMax"]]
        self.price = event["costPerBlock"]

    def CreateNode(self):
        if not self.node:
            ui = clientApi.GetUI(ModName, "residence_selection")
            if not ui:
                ui = clientApi.CreateUI(ModName, "residence_selection", {"isHud": 1, "module": self})
            self.node = ui

    def InitAresidence(self):
        player_pos = get_block_pos(compFactory.CreatePos(self.playerId).GetPos())
        loc1 = list(((x1 - (x2 / 2)) for (x1, x2) in zip(player_pos, self.limit["min"])))
        if loc1[1] < self.limitY[0]:
            loc1[1] = self.limitY[0]
        loc2 = list((((x1 + x2) - 1) for (x1, x2) in zip(loc1, self.limit["min"])))
        if loc2[1] > self.limitY[1]:
            loc2[1] = self.limitY[1]
            loc2[1] = (self.limitY[1] - self.limit["min"][1]) + 1
        if self.node:
            self.node.loc1 = loc1
            self.node.loc2 = loc2
            self.node.Change_Size()
            self.node.RefreshSxfs()

    def DrawResidenceBox(self, pos1, pos2, color=(0.0, 1.0, 0.0, 1.0), bgcolor=None):
        """
        利用特效拉伸绘制领地的包围盒（基于AABB）
        """
        line_path = "textures/sfxs/line"
        white_path = "textures/sfxs/white"
        (x0, y0, z0) = (min(d) for d in zip(pos1, pos2))
        (x1, y1, z1) = (max(d) for d in zip(pos1, pos2))
        (x0, y0, z0) = (x0 + 0.5, y0 + 0.5, z0 + 0.5)
        (x1, y1, z1) = (x1 + 0.5, y1 + 0.5, z1 + 0.5)
        scaleX = ((x1 - x0) / 2.0) + 0.498
        scaleY = ((y1 - y0) / 2.0) + 0.498
        scaleZ = ((z1 - z0) / 2.0) + 0.498
        frameEntityId1 = self.CreateEngineSfx(line_path, ((x1 + x0) / 2.0, (y0 + y1) / 2.0, z0 - 0.498), (0, 0, 0), (scaleX, scaleY, 1))
        frameEntityId2 = self.CreateEngineSfx(line_path, (x0 - 0.498, (y0 + y1) / 2.0, (z1 + z0) / 2.0), (0, 90, 0), (scaleZ, scaleY, 1))
        frameEntityId3 = self.CreateEngineSfx(line_path, ((x1 + x0) / 2.0, y1 + 0.498, (z1 + z0) / 2.0), (90, 0, 0), (scaleX, scaleZ, 1))
        frameEntityId4 = self.CreateEngineSfx(line_path, ((x1 + x0) / 2.0, (y0 + y1) / 2.0, z1 + 0.498), (0, 0, 0), (scaleX, scaleY, 1))
        frameEntityId5 = self.CreateEngineSfx(line_path, (x1 + 0.498, (y0 + y1) / 2.0, (z1 + z0) / 2.0), (0, 90, 0), (scaleZ, scaleY, 1))
        frameEntityId6 = self.CreateEngineSfx(line_path, ((x1 + x0) / 2.0, y0 - 0.498, (z1 + z0) / 2.0), (90, 0, 0), (scaleX, scaleZ, 1))
        frameEntityIdList = [frameEntityId1, frameEntityId2, frameEntityId3, frameEntityId4, frameEntityId5, frameEntityId6]
        for frameEntityId in frameEntityIdList:
            comp = compFactory.CreateFrameAniControl(frameEntityId)
            if bgcolor:
                comp.SetMixColor(tuple(bgcolor))
            comp.SetFaceCamera(False)
            comp.Play()
        f01 = self.CreateEngineSfx(white_path, (x0 - 0.498, (y0 + y1) / 2.0, z0 - 0.498), (0, 0, 0), (0.01, scaleY, 0.01))
        f02 = self.CreateEngineSfx(white_path, (x0 - 0.498, (y0 + y1) / 2.0, z1 + 0.498), (0, 0, 0), (0.01, scaleY, 0.01))
        f03 = self.CreateEngineSfx(white_path, (x1 + 0.498, (y0 + y1) / 2.0, z0 - 0.498), (0, 0, 0), (0.01, scaleY, 0.01))
        f04 = self.CreateEngineSfx(white_path, (x1 + 0.498, (y0 + y1) / 2.0, z1 + 0.498), (0, 0, 0), (0.01, scaleY, 0.01))
        f05 = self.CreateEngineSfx(white_path, ((x0 + x1) / 2, y0 - 0.498, z0 - 0.498), (0, 0, 0), (scaleX, 0.01, 0.01))
        f06 = self.CreateEngineSfx(white_path, ((x0 + x1) / 2, y1 + 0.498, z0 - 0.498), (0, 0, 0), (scaleX, 0.01, 0.01))
        f07 = self.CreateEngineSfx(white_path, ((x0 + x1) / 2, y0 - 0.498, z1 + 0.498), (0, 0, 0), (scaleX, 0.01, 0.01))
        f08 = self.CreateEngineSfx(white_path, ((x0 + x1) / 2, y1 + 0.498, z1 + 0.498), (0, 0, 0), (scaleX, 0.01, 0.01))
        f09 = self.CreateEngineSfx(white_path, (x0 - 0.498, y0 - 0.498, (z0 + z1) / 2), (0, 90, 0), (scaleZ, 0.01, 0.01))
        f10 = self.CreateEngineSfx(white_path, (x1 + 0.498, y1 + 0.498, (z0 + z1) / 2), (0, 90, 0), (scaleZ, 0.01, 0.01))
        f11 = self.CreateEngineSfx(white_path, (x0 - 0.498, y1 + 0.498, (z0 + z1) / 2), (0, 90, 0), (scaleZ, 0.01, 0.01))
        f12 = self.CreateEngineSfx(white_path, (x1 + 0.498, y0 - 0.498, (z0 + z1) / 2), (0, 90, 0), (scaleZ, 0.01, 0.01))
        frameEntityIdList2 = [f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12]
        for frameEntityId in frameEntityIdList2:
            comp = compFactory.CreateFrameAniControl(frameEntityId)
            if color:
                comp.SetMixColor(tuple(color))
            comp.SetFaceCamera(False)
            comp.Play()
        frameEntityIdList.extend(frameEntityIdList2)
        return frameEntityIdList

    def StopResidenceBox(self, frame_list):
        for frameEntityId in frame_list:
            self.DestroyEntity(frameEntityId)

    def StopSelection(self):
        self.StopResidenceBox(self.frame_list)
        del self.frame_list[:]

    def RefreshSxfs(self, loc1, loc2):
        self.StopSelection()
        self.frame_list.extend(self.DrawResidenceBox(loc1, loc2))
