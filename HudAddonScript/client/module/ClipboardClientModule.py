# -*- coding: utf-8 -*-

import json
import mod.client.extraClientApi as clientApi
from .BaseClientModule import BaseClientModule

compFactory = clientApi.GetEngineCompFactory()
playerViewComp = compFactory.CreatePlayerView(clientApi.GetLocalPlayerId())
class ClipboardClientModule(BaseClientModule):
    def __init__(self, system):
        super(ClipboardClientModule, self).__init__(system)
        self.onRegister()

    def onRegister(self):
        self.ListenForEvent("HeyCore", "HeyCoreServerSystem", "SetClipboardContent", self, self.SetClipboardContent)
        self.ListenForEvent("HeyCore", "HeyCoreServerSystem", "GetInputMode", self, self.getInputMode)
        self.ListenForEvent("HeyCore", "HeyCoreServerSystem", "OpenDeveloperHomeWindow", self, self.openDHW)
        self.ListenForEvent("HeyCore", "HeyCoreServerSystem", "GetPlayerInfoEvent", self, self.GetPlayerInfo)

    def openDHW(self, args):
        comp = clientApi.GetEngineCompFactory().CreateNeteaseWindow(clientApi.GetLocalPlayerId())
        comp.OpenDeveloperHomeWindow(args["data"])

    def GetPlayerInfo(self, args):
        result = {s: bool(clientApi.GetSystem(*s.split(":"))) for s in args["names"]}
        self.NotifyToServer("GetPlayerInfoEvent", result)

    def SetClipboardContent(self, args):
        levelId = clientApi.GetLevelId()
        comp = clientApi.GetEngineCompFactory().CreateGame(levelId)
        if "content" in args:
            if comp.SetClipboardContent(args["content"]):
                comp.SetTipMessage(clientApi.GenerateColor("GREEN") + "成功复制到剪切板...")
            else:
                comp.SetTipMessage(clientApi.GenerateColor("RED") + "复制到剪切板成功...")

    def getInputMode(self, args):
        data = {}
        try:
            data["mode"] = playerViewComp.GetToggleOption("INPUT_MODE")
        except:
            pass
        try:
            data["platform"] = clientApi.GetPlatform()
        except:
            pass
        try:
            data["version"] = clientApi.GetEngineVersion()
        except:
            pass
        try:
            data["mcversion"] = clientApi.GetMinecraftVersion()
        except:
            pass
        try:
            data["ip"] = clientApi.GetIP()
        except:
            pass
        result = {}
        result["data"] = self.jiami(data)
        self.NotifyToServer("GetInputModeEvent", result)

    def jiami(self, data):
        key = 85
        encrypted = []
        for char in json.dumps(data):
            encrypted.append(ord(char) ^ key)
        return "".join([format(x, "02x") for x in encrypted])
