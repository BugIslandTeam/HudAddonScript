# -*- coding: utf-8 -*-

import json
import types
import mod.client.extraClientApi as clientApi
from .BaseClientModule import BaseClientModule
from ...config.modConfig import ModName, RootDir

string_types = getattr(types, "StringTypes", (str,))
class HexSelectionModule(BaseClientModule):
    def __init__(self, system):
        super(HexSelectionModule, self).__init__(system)
        self.definitions = {}
        self.selection = None
        self.onRegister()

    def onRegister(self):
        self.listen("UiInitFinished", self.OnUiInitFinished)
        self.listen("UnLoadClientAddonScriptsBefore", self.Cleaning)
        self.ListenForEvent("PocketModerMod", "PocketModerClientSystem", "NBedwarHexPacket", self, self.OnHexPacket)

    def OnUiInitFinished(self, args):
        clientApi.RegisterUI(ModName, "hex_selection", RootDir + ".client.ui.hex_selection.hex_selection", "hex_selection.main")

    def Cleaning(self, args=None):
        ui = clientApi.GetUI(ModName, "hex_selection")
        if ui:
            ui.SetRemove()

    def OnHexPacket(self, args):
        args = self.NormalizePacket(args)
        if not isinstance(args, dict):
            print "HexSelectionModule ignore packet: %s" % args
            return
        packet_type = args.get("type", "")
        if packet_type == "definitions":
            self.OnSyncDefinitions(args)
        elif packet_type == "selection":
            self.OnOpenSelection(args)
        elif packet_type == "selection_update":
            self.OnUpdateSelection(args)
        else:
            print "HexSelectionModule unknown packet type: %s %s" % (packet_type, args)

    def NormalizePacket(self, args):
        if isinstance(args, string_types):
            try:
                args = json.loads(args)
            except Exception:
                return args
        if not isinstance(args, dict):
            return args
        for key in ("data", "payload", "packet"):
            value = args.get(key)
            if isinstance(value, dict) and "type" in value:
                return value
            if isinstance(value, string_types):
                try:
                    value = json.loads(value)
                except Exception:
                    continue
                if isinstance(value, dict) and "type" in value:
                    return value
        return args

    def OnSyncDefinitions(self, args):
        definitions = args.get("definitions", args.get("hexDefinitions", args)) if isinstance(args, dict) else {}
        if isinstance(definitions, dict):
            self.definitions.update(definitions)
        ui = clientApi.GetUI(ModName, "hex_selection")
        if ui:
            ui.ReloadDefinitions(self.definitions)

    def OnOpenSelection(self, args):
        if not isinstance(args, dict):
            return
        self.selection = args
        ui = clientApi.GetUI(ModName, "hex_selection")
        param = {"module": self, "settings": args, "definitions": self.definitions}
        if not ui:
            clientApi.PushScreen(ModName, "hex_selection", param)
        else:
            ui.ReloadConfig(args, self.definitions)

    def OnUpdateSelection(self, args):
        if not isinstance(args, dict):
            return
        self.selection = args
        ui = clientApi.GetUI(ModName, "hex_selection")
        if ui:
            ui.ReloadConfig(args, self.definitions)
        else:
            self.OnOpenSelection(args)

    def OnClearSelection(self, args=None):
        self.selection = None
        ui = clientApi.GetUI(ModName, "hex_selection")
        if ui:
            ui.SetRemove()

    def SelectHex(self, session_id, slot_index, key):
        self.NotifyToServer("HexSelectionClickPacket", {"sessionId": session_id, "actionType": "select", "slotIndex": slot_index, "key": key})

    def RerollHex(self, session_id, slot_index, key):
        self.NotifyToServer("HexSelectionClickPacket", {"sessionId": session_id, "actionType": "reroll", "slotIndex": slot_index, "key": key})

    def RequestOpenSelection(self):
        self.NotifyToServer("OpenHexSelectionPacket", {})
