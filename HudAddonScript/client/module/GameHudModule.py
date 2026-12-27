# -*- coding: utf-8 -*-

from BaseClientModule import BaseClientModule
from HudAddonScript.client.manager.gamehud import GameHudManager
from ..ui.game_hud import game_hud
from ...util.listen import UiInitFinished

class GameHudModule(BaseClientModule):
    def __init__(self, system):
        super(GameHudModule, self).__init__(system)
        self.gamehud_manager = GameHudManager()
        self.onRegister()

    def onRegister(self):
        self.listen(UiInitFinished, self.OnUiInitFinished)
        self.listen_to_pocket_mod("ClientLoginFinishedEvent", self.player_change_server)
        self.listen_to_pocket_mod("SyncGameHudScoreboard", self.SyncGameHudScoreboard)
        self.listen_to_pocket_mod("UpdateGameHudScoreboard", self.UpdateGameHudScoreboard)
        self.listen_to_pocket_mod("CloseGameHudScoreboard", self.CloseGameHudScoreboard)

    def player_change_server(self, args):
        node = game_hud.get_instance()
        if node:
            node.HideUI()
        self.gamehud_manager.clear()

    def CloseGameHudScoreboard(self, args):
        node = game_hud.get_instance()
        if node:
            node.HideUI()
        self.gamehud_manager.clear()

    def SyncGameHudScoreboard(self, args):
        node = self.get_and_create_node()
        node.ShowUI()
        lines = args["lines"]
        self.gamehud_manager.init_lines(lines)

    def UpdateGameHudScoreboard(self, args):
        node = self.get_and_create_node()
        node.ShowUI()
        update_result = True
        for (index, value) in args.iteritems():
            index = int(index)
            result = self.gamehud_manager.update_line(index, value)
            if not result:
                update_result = result
        if not update_result:
            self.NotifyToServer("UpdateNewLine", {})

    def get_and_create_node(self):
        node = game_hud.get_instance()
        if not node:
            node = game_hud.create_screen(isHud=1)
        return node

    def OnUiInitFinished(self, args):
        game_hud.register("game_hud.main")
        self.get_and_create_node()
