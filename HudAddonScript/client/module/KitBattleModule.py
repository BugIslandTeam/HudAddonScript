# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from .BaseClientModule import BaseClientModule
from ..ui.kbhud import kbhud
from ...util.listen import Listen

minecraftEnum = clientApi.GetMinecraftEnum()
compFactory = clientApi.GetEngineCompFactory()
engineName = clientApi.GetEngineNamespace()
engineSystem = clientApi.GetEngineSystemName()
class KitBattleModule(BaseClientModule):
    def __init__(self, system):
        super(KitBattleModule, self).__init__(system)
        self.onRegister()

    def onRegister(self):
        self.listen_to_pocket_mod("ShowKitBattleHudEvent", self.show_kit_battle_hud_buttons)
        self.listen_to_pocket_mod("ShowPlatformEvent", self.show_bedwar_hud_button)
        self.listen_to_pocket_mod("ClientLoginFinishedEvent", self.on_player_switch_server)

    @Listen.on("UiInitFinished")
    def OnUIInitFinished(self, args):
        kbhud.register("kbhud.main")

    def on_player_switch_server(self, event):
        node = kbhud.get_instance()
        if node:
            node.hide_all_buttons()
            node.HideUI()

    def check_node_created(self):
        node = kbhud.get_instance()
        if not node:
            node = kbhud.create_screen(isHud=1)
        return node

    def show_kit_battle_hud_buttons(self, event):
        if "buttons" in event:
            buttons = event["buttons"]
            node = self.check_node_created()
            if node:
                node.show_kit_battle_buttons(set(buttons))

    def show_bedwar_hud_button(self, event):
        node = self.check_node_created()
        if node:
            node.show_bedwar_button()
