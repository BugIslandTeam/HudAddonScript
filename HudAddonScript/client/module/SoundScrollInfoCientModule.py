# -*- coding: utf-8 -*-

import math
import mod.client.extraClientApi as clientApi
from .BaseClientModule import BaseClientModule
from ...config import modConfig
from ..settings.game_setting import SoundScrollinfoUIclsPath, SoundScrollinfoUI, TTL, FADE, GlobalSetting
from ...util import dealunicode
from ...util.Vector import Vector2
from ...util.listen import Listen, LoadClientAddonScriptsAfter

compFactory = clientApi.GetEngineCompFactory()
engineName = clientApi.GetEngineNamespace()
engineSystem = clientApi.GetEngineSystemName()
gameComp = compFactory.CreateGame(clientApi.GetLevelId())
class SoundInfo(object):
    def __init__(self, subtitle, ttl, pos, fade):
        self.subtitle = subtitle
        self.ttl = ttl
        self.fade = fade
        self.message = self.subtitle
        self.pos = pos

    @property
    def alpha(self):
        return min(self.ttl / float(self.fade), 1.0)

    def gettext(self):
        return self.message

    def renew(self, angle):
        if -45 < angle < 45 or angle > 135 or angle < -135:
            self.message = "  " + self.subtitle + "  "
        elif angle < 0:
            self.message = "  " + self.subtitle + " §f>"
        elif angle > 0:
            self.message = "< " + self.subtitle + "  "

    def gettextcolor(self):
        return (1.0, 1.0, 1.0)


class SoundScrollInfoCientModule(BaseClientModule):
    def __init__(self, system):
        self.changeEntries = []
        self.ScrollInfoUINode = None
        self.tickcount = 0
        self.interval = 5
        self.hide = False
        self.HeyConfigSystem = None
        self.global_setting = GlobalSetting()
        self.sound_cn_cache = {}
        super(SoundScrollInfoCientModule, self).__init__(system)

    def PlaySound(self, sound):
        compFactory.CreateCustomAudio(self.playerId).PlayCustomMusic(sound, entityId=self.playerId)

    def Update(self):
        self.hide = not self.global_setting.sound_show
        if self.tickcount >= self.interval:
            self.tickcount = 0
            playerpos = compFactory.CreatePos(self.playerId).GetPos()
            (pitch, yaw) = compFactory.CreateRot(self.playerId).GetRot()
            for e in self.changeEntries:
                direction = Vector2(e.pos[0], e.pos[2]) - Vector2(playerpos[0], playerpos[2])
                if direction.length() == 0:
                    angle = 0
                else:
                    directionangle = (math.asin(direction.normalized().x) * 180) / math.pi
                    if direction.y < 0:
                        directionangle = 180 - directionangle if directionangle > 0 else -180 - directionangle
                    angle = directionangle + yaw
                    if angle > 180:
                        angle = angle - 360
                    elif angle < -180:
                        angle = 360 + angle
                e.renew(angle)
                e.ttl -= self.interval
            self.changeEntries = filter(lambda d: d.ttl > 0, self.changeEntries)
            if self.ScrollInfoUINode:
                self.ScrollInfoUINode.render(self.changeEntries, hide=self.hide)
        else:
            self.tickcount += 1

    def hideme(self):
        self.hide = True

    def showme(self):
        self.hide = False

    @Listen.on("UiInitFinished")
    def onUiInitFinished(self, args):
        clientApi.RegisterUI(modConfig.ModName, SoundScrollinfoUI, SoundScrollinfoUIclsPath, SoundScrollinfoUI + ".subtitle_screen")
        self.ScrollInfoUINode = clientApi.CreateUI(modConfig.ModName, SoundScrollinfoUI, {"isHud": 1})
        self.ScrollInfoUINode = clientApi.GetUI(modConfig.ModName, SoundScrollinfoUI)

    @Listen.on(LoadClientAddonScriptsAfter)
    def onEnable(self, event=None):
        configComp = compFactory.CreateConfigClient(self.levelId)
        config = dealunicode(configComp.GetConfigData("SoundScrollInfoHeyConfig", isGlobal=True))
        if config:
            new_main_config = {}
            for item in config["categories"]["main"]["configs"]:
                key = item["key"]
                value = item["value"]
                new_main_config[key] = value
            configComp.SetConfigData(modConfig.ModName + "Config", new_main_config, isGlobal=True)
            new_debug_config = {}
            for item in config["categories"]["debug"]["configs"]:
                key = item["key"]
                value = item["value"]
                new_debug_config[key] = value
            configComp.SetConfigData(modConfig.ModName + "DebugConfig", new_debug_config, isGlobal=True)
            configComp.SetConfigData("SoundScrollInfoHeyConfig", {}, isGlobal=True)

    @Listen.on("PlaySoundClientEvent")
    def onPlaySoundClientEvent(self, args):
        name = args["name"]
        pos = args["pos"]
        subtitle = None
        if not subtitle:
            if name in self.sound_cn_cache:
                subtitle = self.sound_cn_cache[name]
            else:
                lang = "subtitles." + name
                cn = dealunicode(gameComp.GetChinese(lang))
                if cn != lang:
                    subtitle = cn
                self.sound_cn_cache[name] = subtitle
        if subtitle:
            for info in self.changeEntries:
                if info.subtitle == subtitle:
                    info.ttl = TTL
                    info.pos = pos
                    break
            else:
                self.changeEntries.append(SoundInfo(subtitle, TTL, pos, FADE))
