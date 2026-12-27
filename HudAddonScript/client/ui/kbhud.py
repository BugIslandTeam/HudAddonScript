# -*- coding: utf-8 -*-

from .BaseHudNode import BaseHudNode
from .BaseScreenNode import BASEPATH

SKILL_BUTTON_PATH = BASEPATH + "/kb/skill"
HEAL_BUTTON_PATH = BASEPATH + "/kb/heal"
PLATFORM_BUTTON_PATH = BASEPATH + "/bw/platform"

class kbhud(BaseHudNode):
    def __init__(self, namespace, name, param):
        super(kbhud, self).__init__(namespace, name, param)
        self._bedwar_button_left_time = 0

    def Create(self):
        self.add_button_bind_with(SKILL_BUTTON_PATH, self.click_skill_button)
        self.GetBaseUIControl(SKILL_BUTTON_PATH).SetVisible(False)
        self.add_button_bind_with(HEAL_BUTTON_PATH, self.click_heal_button)
        self.GetBaseUIControl(HEAL_BUTTON_PATH).SetVisible(False)
        self.add_button_bind_with(PLATFORM_BUTTON_PATH, self.click_platform_button)
        self.GetBaseUIControl(PLATFORM_BUTTON_PATH).SetVisible(False)
        self.HideUI()

    def click_platform_button(self):
        self.client_system.NotifyToServer("PlayerUsePlatformEvent", {})

    def click_heal_button(self):
        self.client_system.NotifyToServer("PlayerHealEvent", {})

    def click_skill_button(self):
        self.client_system.NotifyToServer("PlayerSkillEvent", {})

    def hide_all_buttons(self):
        self.GetBaseUIControl(SKILL_BUTTON_PATH).SetVisible(False)
        self.GetBaseUIControl(HEAL_BUTTON_PATH).SetVisible(False)
        self.GetBaseUIControl(PLATFORM_BUTTON_PATH).SetVisible(False)
        self._bedwar_button_left_time = 0

    def show_kit_battle_buttons(self, buttons):
        if buttons:
            self.ShowUI()
        self.GetBaseUIControl(SKILL_BUTTON_PATH).SetVisible("SKILL" in buttons)
        self.GetBaseUIControl(HEAL_BUTTON_PATH).SetVisible("HEAL" in buttons)

    def show_bedwar_button(self):
        self.ShowUI()
        self.GetBaseUIControl(PLATFORM_BUTTON_PATH).SetVisible(True)
        self._bedwar_button_left_time = 180

    def Update(self):
        if self._bedwar_button_left_time > 0:
            self._bedwar_button_left_time -= 1
            if self._bedwar_button_left_time <= 0:
                self.GetBaseUIControl(PLATFORM_BUTTON_PATH).SetVisible(False)
