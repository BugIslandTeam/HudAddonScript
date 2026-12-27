# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from .BaseHudNode import BaseHudNode
from .BaseScreenNode import BASEPATH
from ...util.common import catch

compFactory = clientApi.GetEngineCompFactory()
gameComp = compFactory.CreateGame(clientApi.GetLevelId())
notifyComp = compFactory.CreateTextNotifyClient(clientApi.GetLevelId())
HUD_EMOTE_BUTTON_PATH = BASEPATH + "/root_panel/left/emoji/button_panel/button"
VANILLA_CHAT_BUTTON_PATH = BASEPATH + "/root_panel/left/vanilla_chat/button_panel/button"
VANILLA_SHOP_BUTTON_PATH = BASEPATH + "/root_panel/left/vanilla_shop/button_panel/button"
LOBBY_BUTTON_PATH = BASEPATH + "/root_panel/right/lobby/button_panel/button"
PARTY_BUTTON_PATH = BASEPATH + "/root_panel/left/party/button_panel/button"
REPORT_BUTTON_PATH = BASEPATH + "/root_panel/right/report/button_panel/button"
VANILLA_FOLD_BUTTON_PATH = BASEPATH + "/root_panel/right/vanilla_fold/button_panel/button"
VANILLA_PAUSE_BUTTON_PATH = BASEPATH + "/root_panel/right/vanilla_pause/button_panel/button"
PRE_BIND_BUTTON_TABLE = [
    VANILLA_CHAT_BUTTON_PATH,
    VANILLA_SHOP_BUTTON_PATH,
    LOBBY_BUTTON_PATH,
    PARTY_BUTTON_PATH,
    REPORT_BUTTON_PATH,
    VANILLA_FOLD_BUTTON_PATH,
    VANILLA_PAUSE_BUTTON_PATH
    ]
EXISTS_DYNAMIC_BUTTONS = {}

class PocketHudButtonsScreen(BaseHudNode):
    ui_key = "pocket_hud_buttons"
    def __init__(self, namespace, name, param):
        super(PocketHudButtonsScreen, self).__init__(namespace, name, param)
        self._system = None
        self._waiting_timer = None
        self._cooling_timer = None
        self.add_button_bind(VANILLA_CHAT_BUTTON_PATH, self.on_vanilla_chat_button_binding)
        self.add_button_bind(VANILLA_SHOP_BUTTON_PATH, self.on_vanilla_shop_button_binding)
        self.add_button_bind(LOBBY_BUTTON_PATH, self.on_click_lobby_button_binding)
        self.add_button_bind(PARTY_BUTTON_PATH, self.on_click_party_button_binding)
        self.add_button_bind(REPORT_BUTTON_PATH, self.on_click_report_button_binding)
        self.add_button_bind(VANILLA_FOLD_BUTTON_PATH, self.on_vanilla_fold_button_binding)
        self.add_button_bind(VANILLA_PAUSE_BUTTON_PATH, self.on_vanilla_pause_button_binding)

    def add_dynamic_button(self, name, position=None, size=None, path=None, anchor=None, **kwargs):
        base_control = self.GetBaseUIControl(BASEPATH)
        if not base_control:
            return False
        button_control = base_control.GetChildByName(name)
        if not button_control:
            button_control = self.CreateChildControl("pocket_hud_buttons.sample_button", name, base_control)
        if position:
            if isinstance(position, (list, tuple)) and len(position) >= 2:
                button_control.SetFullPosition("x", {"absoluteValue": position[0]})
                button_control.SetFullPosition("y", {"absoluteValue": position[1]})
            elif isinstance(position, dict):
                for axis in position:
                    button_control.SetFullPosition(axis, position[axis])
        if size:
            if isinstance(size, (list, tuple)) and len(size) >= 2:
                button_control.SetFullSize("x", {"absoluteValue": size[0]})
                button_control.SetFullSize("y", {"absoluteValue": size[1]})
            elif isinstance(size, dict):
                for axis in size:
                    button_control.SetFullSize(axis, size[axis])
        if anchor:
            if isinstance(anchor, (list, tuple)):
                button_control.SetAnchorFrom(anchor[0])
                if len(anchor) > 1:
                    button_control.SetAnchorTo(anchor[1])
            elif isinstance(anchor, str):
                button_control.SetAnchorFrom(anchor)
                button_control.SetAnchorTo(anchor)
        if path is not None:
            button_image = button_control.GetChildByName("button_image")
            if button_image:
                button_image.asImage().SetSprite(path)
        self.add_button_event_handler(button_control.GetPath(), touch_down=self.on_button_touch, touch_up=self.on_button_touch, touch_cancel=self.on_button_touch_cancel)
        self.add_button_bind(button_control.GetPath(), self.on_click_button, name)
        return True

    def remove_dynamic_button(self, name):
        base_control = self.GetBaseUIControl(BASEPATH)
        if not base_control:
            return False
        button_control = base_control.GetChildByName(name)
        if button_control:
            self.remove_button_bind(button_control.GetPath())
            self.RemoveChildControl(button_control)

    def on_click_button(self, name):
        self.client_system.NotifyToServer("PlayerClickDynamicButton", {"name": name})

    @property
    def lobby_hud_module(self):
        system = self.client_system
        if system and hasattr(system, "LobbyHudModule"):
            return system.LobbyHudModule

    @catch
    def Create(self):
        for path in PRE_BIND_BUTTON_TABLE:
            self.add_button_event_handler(path, touch_down=self.on_button_touch, touch_up=self.on_button_touch, touch_cancel=self.on_button_touch_cancel)
        pocket_fashion_system = clientApi.GetSystem("PocketFashion", "PocketFashionClientSystem")
        if pocket_fashion_system and hasattr(pocket_fashion_system, "EmoteWheelClientModule"):
            module = pocket_fashion_system.EmoteWheelClientModule
            self.add_button_event_handler(HUD_EMOTE_BUTTON_PATH, touch_down=module.on_emote_button_touch_down, touch_up=module.on_emote_button_touch_up, touch_cancel=module.on_emote_button_touch_cancel)
        for name in EXISTS_DYNAMIC_BUTTONS:
            self.add_dynamic_button(name, **EXISTS_DYNAMIC_BUTTONS[name])
        if self.lobby_hud_module:
            self.lobby_hud_module.hide_vanilla_buttons(with_timer=True)

    def on_click_report_button_binding(self):
        self.client_system.NotifyToServer("NPlayerReportEvent", {})

    @staticmethod
    def on_vanilla_chat_button_binding():
        clientApi.OpenChatGui()

    @staticmethod
    def on_vanilla_fold_button_binding():
        clientApi.OpenFoldGui()

    @staticmethod
    def on_vanilla_pause_button_binding():
        clientApi.OpenPauseGui()

    def on_vanilla_shop_button_binding(self):
        platform = clientApi.GetPlatform()
        if platform != 0:
            clientApi.OpenNeteaseStoreGui("", "")
        else:
            self.client_system.NotifyToServer("NPlayerOpenShopEvent", {})

    def on_click_lobby_button_binding(self):
        if self._cooling_timer:
            notifyComp.SetLeftCornerNotify("§c按钮冷却中!")
            return
        if self._waiting_timer:
            gameComp.CancelTimer(self._waiting_timer)
            self._waiting_timer = None
            notifyComp.SetLeftCornerNotify("§c已取消传送!")
            self.back_lobby_timer_cool_down()
        else:
            self.back_lobby_timer_waiting_for_cancel()

    def on_click_party_button_binding(self):
        self.client_system.NotifyToServer("NPlayerPartyEvent", {})

    def back_lobby_timer_waiting_for_cancel(self, countdown=3):
        self.client_system.NotifyToServer("NPlayer_Touch_Lobby_Button", {})
        self._waiting_timer = None

    def back_lobby_timer_cool_down(self, cooldown=1):
        if self._cooling_timer:
            self._cooling_timer = None
        else:
            self._cooling_timer = gameComp.AddTimer(cooldown, self.back_lobby_timer_cool_down)

    def reset_back_lobby_timer(self):
        if self._waiting_timer:
            gameComp.CancelTimer(self._waiting_timer)
            self._waiting_timer = None
        if self._cooling_timer:
            gameComp.CancelTimer(self._cooling_timer)
            self._cooling_timer = None
