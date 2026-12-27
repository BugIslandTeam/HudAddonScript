# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from .BaseClientModule import BaseClientModule
from ...config.modConfig import ModName, RootDir

minecraftEnum = clientApi.GetMinecraftEnum()
compFactory = clientApi.GetEngineCompFactory()
engineName = clientApi.GetEngineNamespace()
engineSystem = clientApi.GetEngineSystemName()
class MeetConditionRewardModule(BaseClientModule):
    def __init__(self, system):
        super(MeetConditionRewardModule, self).__init__(system)
        self.onRegister()

    def onRegister(self):
        self.listen("UiInitFinished", self.onUiInitFinished)
        self.ListenForEvent("HeyNewbie", "HeyNewbieServerSystem", "sendFirstChargeInfoEvent", self, self.OpenFirstChargeUI)
        self.ListenForEvent("HeyNewbie", "HeyNewbieServerSystem", "sendNewbieLoginInfoEvent", self, self.OpenNewbieLoginInfoUI)
        self.ListenForEvent("HeyNewbie", "HeyNewbieServerSystem", "openNeteaseStore", self, self.onOpenNeteaseStoreEvent)
        self.listen("UnLoadClientAddonScriptsBefore", self.Cleaning)

    def Cleaning(self, args=None):
        ui = clientApi.GetUI(ModName, "meet_condition_reward")
        if ui:
            ui.SetRemove()

    def OpenFirstChargeUI(self, event):
        self.OpenUI("FIRSTCHARGE", event)

    def OpenUI(self, menu_type, config):
        ui = clientApi.GetUI(ModName, "meet_condition_reward")
        if not ui:
            clientApi.PushScreen(ModName, "meet_condition_reward", {"module": self, "type": menu_type, "settings": config})
        else:
            ui.reload_ui(menu_type, config)

    def OpenNewbieLoginInfoUI(self, event):
        self.OpenUI("NEWBIELOGIN", event)

    def onUiInitFinished(self, args):
        clientApi.RegisterUI(ModName, "meet_condition_reward", RootDir + ".client.ui.meet_condition_reward.meet_condition_reward", "meet_condition_reward.reward_screen")

    def onOpenNeteaseStoreEvent(self, event):
        group = event["group"]
        item = event["item"]
        self.OpenNeteaseStore(categoryName=group, itemName=item)

    def OpenNeteaseStore(self, categoryName="", itemName=""):
        clientApi.OpenNeteaseStoreGui(categoryName, itemName)

    def UseMore(self):
        self.NotifyToServer("PlayerUseMoreButtonEvent", {})

    def GetReward(self):
        self.NotifyToServer("PlayerGetChargeRewardEvent", {})
        return True

    def GetLoginReward(self, day):
        self.NotifyToServer("PlayerGetLoginRewardEvent", {"day": day + 1})
        return True
