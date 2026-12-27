# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from HudAddonScript.client.manager.gamehud import GameHudManager
from .BaseHudNode import BaseHudNode
from .BaseScreenNode import BASEPATH
from ...config.modConfig import ModName

ViewBinder = clientApi.GetViewBinderCls()
game_hud_panel_path = BASEPATH + "/game_hud_panel"
class game_hud(BaseHudNode):
    ui_key = "game_hud"
    def __init__(self, namespace, name, param):
        super(game_hud, self).__init__(namespace, name, param)
        self.gamehud_manager = GameHudManager()

    def Create(self):
        self.HideUI()

    def HideUI(self):
        self.gamehud_manager.visible = False
        super(game_hud, self).HideUI()
        self._update_horn_position()

    def ShowUI(self):
        self.gamehud_manager.visible = True
        super(game_hud, self).ShowUI()
        self._update_horn_position()

    def _update_horn_position(self):
        horn_node = clientApi.GetUI(ModName, "horn")
        if horn_node:
            horn_node.UpdatePosition()

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#game_entries_grid.item_count")
    def item_count(self):
        return self.gamehud_manager.total

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "game_entries_collection", "#label_text")
    def text_content(self, index):
        if index < self.gamehud_manager.total:
            return self.gamehud_manager.get_line_by_index(index)
        return ""
