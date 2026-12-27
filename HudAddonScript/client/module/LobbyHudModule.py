# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from .BaseClientModule import BaseClientModule
from ..ui.pocket_hud_buttons import PocketHudButtonsScreen, EXISTS_DYNAMIC_BUTTONS
from ...util.listen import UiInitFinished, Listen

compFactory = clientApi.GetEngineCompFactory()
gameComp = compFactory.CreateGame(clientApi.GetLevelId())
from HudAddonScript.config.modConfig import ModName
import mod.client.extraClientApi as clientApi

class LobbyHudModule(BaseClientModule):
    def __init__(self, system):
        super(LobbyHudModule, self).__init__(system)
        self.listen_to_pocket_mod("ClientLoginFinishedEvent", self.on_player_switch_server)
        self.listen_to_pocket_mod("AddDynamicButton", self.add_dynamic_button_from_server)
        self.entityComp = clientApi.GetEngineCompFactory().CreateAttr(clientApi.GetLocalPlayerId())
        self.listen("OnScriptTickClient", self.force_sprint)
        self.enable = False
        self.cooldown = 0
        self.last_status = True
        self.version = clientApi.GetEngineVersion()
        gameComp.AddTimer(3, self.hide_vanilla_buttons)
        gameComp.AddTimer(10, self.hide_vanilla_buttons)
        gameComp.AddTimer(30, self.hide_vanilla_buttons)

    def force_sprint(self):
        if self.enable:
            node = clientApi.GetUI(ModName, "game_helpers")
            if node:
                node.resetControlState()

    def hide_vanilla_buttons(self, with_timer=False):
        TopUIName = clientApi.GetTopUI()
        if TopUIName != "hud_screen":
            return
        clientApi.HidePauseGUI(True)
        clientApi.HideWalkGui(True)
        clientApi.HideFoldGUI(True)
        clientApi.HideChatGUI(True)
        clientApi.HideEmoteGUI(True)
        clientApi.HideVoiceGUI(True)
        clientApi.HideReportGUI(True)
        clientApi.HideNeteaseStoreGui(True)
        clientApi.HideChangePersonGui(True)
        shopComp = compFactory.CreateNeteaseShop(clientApi.GetLevelId())
        shopComp.HideShopGate()
        if with_timer:
            gameComp.AddTimer(3, clientApi.HideNeteaseStoreGui, True)
            gameComp.AddTimer(10, clientApi.HideNeteaseStoreGui, True)
            gameComp.AddTimer(30, clientApi.HideNeteaseStoreGui, True)
            gameComp.AddTimer(3, shopComp.HideShopGate)
            gameComp.AddTimer(10, shopComp.HideShopGate)
            gameComp.AddTimer(30, shopComp.HideShopGate)

    @Listen.on(UiInitFinished)
    def on_ui_init_finished(self, args=None):
        self.enable = True
        gameComp.AddTimer(1, PocketHudButtonsScreen.register("pocket_hud_buttons.main"))
        gameComp.AddTimer(1, PocketHudButtonsScreen.create_screen(isHud=1))

    def on_player_switch_server(self, args):
        ui = PocketHudButtonsScreen.get_instance()
        if ui:
            ui.reset_back_lobby_timer()
        for (name, config) in list(EXISTS_DYNAMIC_BUTTONS.items()):
            if "__remove_timer__" in config:
                gameComp.CancelTimer(config["__remove_timer__"])
            if ui:
                ui.remove_dynamic_button(name)
            EXISTS_DYNAMIC_BUTTONS.pop(name)
        self.hide_vanilla_buttons()

    def add_dynamic_button_from_server(self, buttons):
        node = PocketHudButtonsScreen.get_instance()
        for name in buttons:
            config = buttons[name]
            if name not in EXISTS_DYNAMIC_BUTTONS:
                EXISTS_DYNAMIC_BUTTONS[name] = config
            else:
                EXISTS_DYNAMIC_BUTTONS[name].update(config)
            if node:
                node.add_dynamic_button(name, **config)
            if "time" in config:
                dura = config["time"]
                if "__remove_timer__" in EXISTS_DYNAMIC_BUTTONS[name]:
                    gameComp.CancelTimer(EXISTS_DYNAMIC_BUTTONS[name]["__remove_timer__"])
                EXISTS_DYNAMIC_BUTTONS[name]["__remove_timer__"] = gameComp.AddTimer(dura, self.dynamic_button_timeup, name)

    def dynamic_button_timeup(self, name):
        if name in EXISTS_DYNAMIC_BUTTONS:
            EXISTS_DYNAMIC_BUTTONS.pop(name)
        node = PocketHudButtonsScreen.get_instance()
        if node:
            node.remove_dynamic_button(name)
