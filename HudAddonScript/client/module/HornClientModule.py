# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from .BaseClientModule import BaseClientModule
from ...config.modConfig import ModName, RootDir

minecraftEnum = clientApi.GetMinecraftEnum()
compFactory = clientApi.GetEngineCompFactory()
engineName = clientApi.GetEngineNamespace()
engineSystem = clientApi.GetEngineSystemName()
from ..settings.game_setting import GlobalSetting
import heapq

class PriorityQueue(object):
    def __init__(self):
        self.queue = []
        self._index = 0

    def put(self, item, priority):
        heapq.heappush(self.queue, (-priority, self._index, item))
        self._index += 1

    def get(self):
        return heapq.heappop(self.queue)[-1]

    @property
    def has_next(self):
        if self.queue:
            return True
        return False


NativeScreenManager = clientApi.GetNativeScreenManagerCls()
NativeScreenDataType = clientApi.GetMinecraftEnum().NativeScreenDataType
manager = NativeScreenManager.instance()
BASEPATH = "/variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel"

class HornClientModule(BaseClientModule):
    def __init__(self, system):
        super(HornClientModule, self).__init__(system)
        self.node = None
        self.queue = PriorityQueue()
        self.hide = False
        self.global_setting = GlobalSetting()
        if hasattr(manager, "RegisterScreenProxy"):
            manager.RegisterScreenProxy("netease_chat_extension.netease_chat_screen", RootDir + ".client.proxy.chat_screen_proxy.chat_screen_proxy")
            manager.RegisterScreenProxy("netease_chat.netease_chat_screen", RootDir + ".client.proxy.chat_screen_proxy.chat_screen_proxy")
        else:
            manager.RegisterCustomControl(["netease_chat_extension.netease_chat_screen", BASEPATH], "horn_editor.register_panel", RootDir + ".client.proxy.chat_screen_proxy.chat_screen_proxy")
            manager.RegisterCustomControl(["netease_chat.netease_chat_screen", BASEPATH], "horn_editor.register_panel", RootDir + ".client.proxy.chat_screen_proxy.chat_screen_proxy")
        self.onRegister()

    def Destroy(self):
        if hasattr(manager, "RegisterScreenProxy"):
            manager.UnRegisterScreenProxy("netease_chat_extension.netease_chat_screen", RootDir + ".client.proxy.chat_screen_proxy.chat_screen_proxy")
            manager.UnRegisterScreenProxy("netease_chat.netease_chat_screen", RootDir + ".client.proxy.chat_screen_proxy.chat_screen_proxy")
        else:
            manager.UnRegisterCustomControl(["netease_chat_extension.netease_chat_screen", BASEPATH], "horn_editor.register_panel")
            manager.UnRegisterCustomControl(["netease_chat.netease_chat_screen", BASEPATH], "horn_editor.register_panel")

    def onRegister(self):
        self.listen("UiInitFinished", self.OnUiInitFinished)
        self.ListenForEvent("PocketModerMod", "PocketModerClientSystem", "addHorn", self, self.onAddHorn)
        self.ListenForEvent("PocketModerMod", "PocketModerClientSystem", "openEditHorn", self, self.openEditHorn)
        self.listen("UnLoadClientAddonScriptsBefore", self.Cleaning)

    def Cleaning(self, args=None):
        ui = clientApi.GetUI(ModName, "horn_editor")
        if ui:
            ui.SetRemove()

    def OnUiInitFinished(self, args):
        clientApi.RegisterUI(ModName, "horn", RootDir + ".client.ui.horn.horn", "horn.horn_screen")
        clientApi.RegisterUI(ModName, "horn_editor", RootDir + ".client.ui.horn_editor.horn_editor", "horn_editor.editor_screen")
        ui = clientApi.GetUI(ModName, "horn_editor")
        if not ui:
            ui = clientApi.CreateUI(ModName, "horn", {"isHud": 1, "module": self})
        self.node = ui
        if self.queue.has_next and self.node.timer is None:
            self.PlayNext()

    def sendHorn(self, message, key):
        self.NotifyToServer("SendHorn", {"key": key, "message": message})

    def tryOpenHornEdit(self):
        self.NotifyToServer("ChatOpenHorn", {})

    def openEditHorn(self, event):
        ui = clientApi.GetUI(ModName, "horn_editor")
        if not ui:
            clientApi.PushScreen(ModName, "horn_editor", {"module": self, "settings": event})

    def onAddHorn(self, event):
        self.hide = self.global_setting.horn_hide
        if self.hide:
            return
        priority = event["priority"]
        self.queue.put(event, priority)
        if self.node and self.node.timer is None:
            self.PlayNext()

    def PlayNext(self):
        self.hide = self.global_setting.horn_hide
        if self.hide:
            return
        if self.queue.has_next and self.node:
            item = self.queue.get()
            self.node.Play(item, fast=self.queue.has_next)
