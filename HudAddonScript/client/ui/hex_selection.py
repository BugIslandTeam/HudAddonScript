# -*- coding: utf-8 -*-

import weakref
import types
import mod.client.extraClientApi as clientApi
from .BaseScreenNode import BaseScreenNode

ViewBinder = clientApi.GetViewBinderCls()
string_types = getattr(types, "StringTypes", (str,))
class hex_selection(BaseScreenNode):
    ui_key = "hex_selection"
    def __init__(self, namespace, name, param):
        super(hex_selection, self).__init__(namespace, name, param)
        self.module = None
        self.config = {}
        self.definitions = {}
        self.session_id = 0
        self.current_keys = []
        self.refresh_used = []
        self.pending_refresh = []
        if param and isinstance(param, dict):
            module = param.get("module")
            if module:
                self.module = module if isinstance(module, weakref.ProxyTypes) else weakref.proxy(module)
            self.config = param.get("settings", {})
            self.definitions = param.get("definitions", {})
        self.BuildCache()

    def Create(self):
        if not self.current_keys:
            self.SetRemove()

    def ReloadDefinitions(self, definitions):
        if isinstance(definitions, dict):
            self.definitions = definitions
        self.UpdateScreen()

    def ReloadConfig(self, config, definitions=None):
        self.config = config if isinstance(config, dict) else {}
        if isinstance(definitions, dict):
            self.definitions = definitions
        self.BuildCache()
        if not self.current_keys:
            self.SetRemove()
            return
        self.UpdateScreen()

    def BuildCache(self):
        config = self.config if isinstance(self.config, dict) else {}
        self.session_id = config.get("sessionId", config.get("session_id", 0))
        self.current_keys = self.GetListValue(config, ("hexKeys", "hex_keys", "keys", "hexes", "options"))
        refresh_used = self.GetListValue(config, ("refreshUsed", "refresh_used"))
        self.refresh_used = list(refresh_used) if refresh_used else [False for _ in self.current_keys]
        while len(self.refresh_used) < len(self.current_keys):
            self.refresh_used.append(False)
        self.pending_refresh = [False for _ in self.current_keys]

    def GetListValue(self, config, names):
        for name in names:
            value = config.get(name)
            if value is None:
                continue
            if isinstance(value, (list, tuple)):
                return list(value)
            return [value]
        return []

    def GetDefinitionText(self, key):
        definition = self.definitions.get(key, "")
        if isinstance(definition, dict):
            name = definition.get("name", definition.get("display", key))
            desc = definition.get("description", definition.get("desc", ""))
            if isinstance(desc, list):
                desc = "\n".join(desc)
            return (name, desc)
        if not definition:
            return (key, "暂无天赋说明")
        if not isinstance(definition, string_types):
            definition = str(definition)
        lines = definition.split("\n")
        name = lines[0] if lines else key
        desc = "\n".join(lines[1:]) if len(lines) > 1 else "暂无天赋说明"
        return (name, desc)

    def GetKey(self, index):
        if 0 <= index < len(self.current_keys):
            return self.current_keys[index]
        return ""

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.close_node")
    def ClickClose(self, args):
        clientApi.PopScreen()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "hex_selection.choose")
    def ClickChoose(self, args):
        index = int(args.get("#collection_index", 0))
        key = self.GetKey(index)
        if self.module and key:
            self.module.SelectHex(self.session_id, index, key)
        clientApi.PopScreen()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "hex_selection.refresh")
    def ClickRefresh(self, args):
        index = int(args.get("#collection_index", 0))
        if index < 0 or index >= len(self.current_keys):
            return
        if self.refresh_used[index]:
            return
        if index < len(self.pending_refresh) and self.pending_refresh[index]:
            return
        key = self.GetKey(index)
        if not key:
            return
        if self.module:
            self.module.RerollHex(self.session_id, index, key)
        self.pending_refresh[index] = True
        self.UpdateScreen()

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#hex_total")
    def GetHexTotal(self):
        return len(self.current_keys)

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "hex_items", "#hex_name")
    def GetHexName(self, index):
        (name, desc) = self.GetDefinitionText(self.GetKey(index))
        return name

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "hex_items", "#hex_desc")
    def GetHexDesc(self, index):
        (name, desc) = self.GetDefinitionText(self.GetKey(index))
        return desc

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "hex_items", "#hex_key")
    def GetHexKey(self, index):
        return self.GetKey(index)

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "hex_items", "#hex_texture")
    def GetHexTexture(self, index):
        key = self.GetKey(index)
        if key:
            return "textures/ui/hexbw/" + key
        return "textures/ui/hexbw/refresh"

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "hex_items", "#refresh_text")
    def GetRefreshText(self, index):
        if index < len(self.pending_refresh) and self.pending_refresh[index]:
            return "刷新中"
        if index < len(self.refresh_used) and self.refresh_used[index]:
            return "已刷新"
        return "刷新"

    @ViewBinder.binding_collection(ViewBinder.BF_BindBool, "hex_items", "#refresh_enabled")
    def GetRefreshEnabled(self, index):
        if index < 0 or index >= len(self.current_keys):
            return False
        if index < len(self.pending_refresh) and self.pending_refresh[index]:
            return False
        return index < len(self.refresh_used) and not self.refresh_used[index]

    @ViewBinder.binding_collection(ViewBinder.BF_BindBool, "hex_items", "#refresh_disabled")
    def GetRefreshDisabled(self, index):
        return not self.GetRefreshEnabled(index)
