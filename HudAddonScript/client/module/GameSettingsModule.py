# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from HudAddonScript.client.ui.game_setting.cross_hair_adjuster import CrossHairAdjusterScreen
from HudAddonScript.client.ui.game_setting.helpers import GameHelpersScreen
from .BaseClientModule import BaseClientModule
from ..settings.game_setting import ResourceManager, GlobalSetting, GlobalPosition, CrossHairSetting
from ...config.modConfig import ModName, RootDir
from ...util.listen import LoadClientAddonScriptsAfter, Listen

minecraftEnum = clientApi.GetMinecraftEnum()
compFactory = clientApi.GetEngineCompFactory()
engineName = clientApi.GetEngineNamespace()
engineSystem = clientApi.GetEngineSystemName()
GAME_SETTINGS = "game_settings"
DEBUG = True

NativeScreenManager = clientApi.GetNativeScreenManagerCls()
NativeScreenDataType = clientApi.GetMinecraftEnum().NativeScreenDataType
manager = NativeScreenManager.instance()
class GameSettingsModule(BaseClientModule):
    def __init__(self, system):
        super(GameSettingsModule, self).__init__(system)
        compFactory.CreateItem(self.levelId).GetUserDataInEvent("OnCarriedNewItemChangedClientEvent")
        self.global_setting = GlobalSetting()
        self.resource_manager = ResourceManager()
        self.update_log_text = ""
        self.node = None
        if hasattr(manager, "RegisterScreenProxy"):
            manager.RegisterScreenProxy("pause.pause_screen", RootDir + ".client.proxy.pause_screen_proxy.pause_screen_proxy")
        self.onRegister()

    def Destroy(self):
        if hasattr(manager, "RegisterScreenProxy"):
            manager.UnRegisterScreenProxy("pause.pause_screen", RootDir + ".client.proxy.pause_screen_proxy.pause_screen_proxy")

    def onRegister(self):
        self.listen("UiInitFinished", self.OnUIInitFinished)
        self.listen("UnLoadClientAddonScriptsBefore", self.Cleaning)
        self.listen("OnCarriedNewItemChangedClientEvent", self.onCarriedNewItem)
        self.listen("OffhandItemChangedClientEvent", self.onOffHandItemChange)
        self.listen("PushScreenEvent", self.onPushScreenEvent)
        self.listen("PopScreenEvent", self.onPopScreenEvent)
        self.ListenForEvent("HeyCore", "HeyCoreServerSystem", "HeyCoreResourceSyncEvent", self, self.ReceiveResourceConfigs)
        self.ListenForEvent("HeyCore", "HeyCoreServerSystem", "HeyCoreResourceManageEvent", self, self.OpenResourceManageUI)
        self.ListenForEvent("HeyCore", "HeyCoreServerSystem", "HeyCoreUpdateLogSyncEvent", self, self.ReceiveUpdateLog)
        self.ListenForEvent("HeyCore", "HeyCoreServerSystem", "HeyCoreGlobalSettingSyncEvent", self, self.ReceiveGlobalConfig)
        self.ListenForEvent("HeyCore", "HeyCoreServerSystem", "HeyCoreOpenGlobalSettingEvent", self, self.OpenGlobalSetting)

    @Listen.on(LoadClientAddonScriptsAfter)
    def on_enable(self, event):
        self.global_setting.load()
        GlobalPosition().load()
        CrossHairSetting().load()

    def onPopScreenEvent(self, event):
        if self.node:
            self.node.release_change_perspective()
        if event["namespace"] == "game_settings.game_setting_screen" and self.node:
            self.node.SettingChangeCheck()
            self.node.UpdateNode()
        if event["namespace"] == "game_helper_adjuster.game_helper_adjuster_screen" and self.node:
            self.node.initGlobalPosition()
            self.node.UpdateNode()

    def onPushScreenEvent(self, event):
        if self.node:
            self.node.release_change_perspective()

    def onCarriedNewItem(self, event):
        if self.global_setting.hud_item_info_display:
            item = event["itemDict"]
            if item and item["newItemName"] == "minecraft:air":
                item = None
            if self.node:
                self.node.setMainHand(item)

    def onOffHandItemChange(self, event):
        if self.global_setting.hud_item_info_display and self.node:
            self.node.checkOffHand()

    def ReceiveGlobalConfig(self, event):
        self.global_setting.update_config(event["settings"])
        if self.node:
            self.node.SettingChangeCheck()
            self.node.UpdateNode()

    def ReceiveResourceConfigs(self, event):
        self.resource_manager.load_resource_config(event)
        ui = clientApi.GetUI(ModName, GAME_SETTINGS)
        if ui:
            ui.SetResourceManagerAvailable()
            ui.UpdateNode()

    def ReceiveUpdateLog(self, event):
        text = event.get("content", event.get("logs", ""))
        if isinstance(text, list):
            text = "\n".join(text)
        self.update_log_text = text
        if hasattr(self, "instance") and self.instance:
            self.instance.UpdateScreen()

    def HasUpdateLog(self):
        return bool(self.update_log_text)

    def GetUpdateLogText(self):
        return self.update_log_text

    def OpenResourceManageUI(self, event):
        self.resource_manager.load_player_config(event)
        if event["open"] is False:
            return
        ui = clientApi.GetUI(ModName, GAME_SETTINGS)
        if not ui:
            clientApi.PushScreen(ModName, GAME_SETTINGS, {"module": self, "default": 1})
        else:
            ui.SetResourceManagerAvailable()
            ui.UpdateNode()

    def OpenGlobalSetting(self, event=None):
        self.RequestResourceConfig()
        ui = clientApi.GetUI(ModName, GAME_SETTINGS)
        if not ui:
            clientApi.PushScreen(ModName, GAME_SETTINGS, {"module": self, "default": 0})

    def RequestResourceConfig(self):
        self.NotifyToServer("HeyCoreResourceSyncEvent", {})

    def UpdateResourcepack(self, packs):
        self.NotifyToServer("HeyCoreResourceManageEvent", {"resources": packs})

    def UpdateGlobalSetting(self):
        self.NotifyToServer("HeyCoreGlobalSettingSyncEvent", {"settings": self.global_setting.dump()})

    def LoadMoreResourcepack(self, packid):
        self.NotifyToServer("HeyCoreResourceInfoEvent", {"id": packid})

    def Cleaning(self, args=None):
        ui = clientApi.GetUI(ModName, "game_helper_adjuster")
        if ui:
            ui.SetRemove()
        ui = clientApi.GetUI(ModName, GAME_SETTINGS)
        if ui:
            ui.SetRemove()
        ui = clientApi.GetUI(ModName, "game_helpers")
        if ui:
            ui.SetRemove()

    def OnUIInitFinished(self, event):
        clientApi.RegisterUI(ModName, GAME_SETTINGS, RootDir + ".client.ui.game_setting.settings.game_settings", "game_settings.game_setting_screen")
        clientApi.RegisterUI(ModName, "game_helper_adjuster", RootDir + ".client.ui.game_setting.adjuster.game_helper_adjuster", "game_helper_adjuster.game_helper_adjuster_screen")
        GameHelpersScreen.register("game_helpers.main")
        CrossHairAdjusterScreen.register("cross_hair_adjuster.cross_hair_adjuster_screen")
        ui = clientApi.GetUI(ModName, "game_helpers")
        if ui:
            self.node = ui
        else:
            self.node = clientApi.CreateUI(ModName, "game_helpers", {"isHud": 1})
