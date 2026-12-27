# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from copy import deepcopy
from ...config.model.base import BaseConfig
from ...config.model.client import ClientSavableConfig
from ...util.common import Singleton

SoundScrollinfoUI = "sound_scroll_info"
SoundScrollinfoUIclsPath = "HudAddonScript.client.module.ui.sound_scroll_info.sound_scroll_info"
TTL = 60
FADE = 20

ConfigVersion = 4
compFactory = clientApi.GetEngineCompFactory()
class CrossHairEasyMode(BaseConfig):
    def __init__(self):
        self.color = "#FFFFFFFF"
        self.length = 6
        self.width = 1
        self.space = 5
        self.rotate = 0
        self.center = True


class CrossHairAdvancedMode(BaseConfig):
    def __init__(self, color="#FFFFFFFF", size=(1, 1), offset=(0, 0), rotate=0, visible=True):
        self.color = color
        self.size = list(size)
        self.offset = list(offset)
        self.rotate = rotate
        self.visible = visible


class CrossHairSetting(ClientSavableConfig):
    _KEY = "bjd_game_global_setting_cross_hair"
    _ISGLOBAL = True

    easy = CrossHairEasyMode()
    advanced = [
    CrossHairAdvancedMode(color="#FFFFFFFF", size=(1, 1), offset=(0, 0), rotate=0, visible=True),
    CrossHairAdvancedMode(color="#FFFFFFFF", size=(6, 1), offset=(-8, 0), rotate=0, visible=True),
    CrossHairAdvancedMode(color="#FFFFFFFF", size=(6, 1), offset=(8, 0), rotate=0, visible=True),
    CrossHairAdvancedMode(color="#FFFFFFFF", size=(1, 6), offset=(0, -8), rotate=0, visible=True),
    CrossHairAdvancedMode(color="#FFFFFFFF", size=(1, 6), offset=(0, 8), rotate=0, visible=True)
    ]
    def __init__(self):
        self.mode = 0
        self.easy = CrossHairEasyMode()
        self.advanced = [
    CrossHairAdvancedMode(color="#FFFFFFFF", size=(1, 1), offset=(0, 0), rotate=0, visible=True),
    CrossHairAdvancedMode(color="#FFFFFFFF", size=(6, 1), offset=(-8, 0), rotate=0, visible=True),
    CrossHairAdvancedMode(color="#FFFFFFFF", size=(6, 1), offset=(8, 0), rotate=0, visible=True),
    CrossHairAdvancedMode(color="#FFFFFFFF", size=(1, 6), offset=(0, -8), rotate=0, visible=True),
    CrossHairAdvancedMode(color="#FFFFFFFF", size=(1, 6), offset=(0, 8), rotate=0, visible=True)
    ]

    def reset(self):
        self.easy = CrossHairEasyMode()
        self.advanced = [
    CrossHairAdvancedMode(color="#FFFFFFFF", size=(1, 1), offset=(0, 0), rotate=0, visible=True),
    CrossHairAdvancedMode(color="#FFFFFFFF", size=(6, 1), offset=(-8, 0), rotate=0, visible=True),
    CrossHairAdvancedMode(color="#FFFFFFFF", size=(6, 1), offset=(8, 0), rotate=0, visible=True),
    CrossHairAdvancedMode(color="#FFFFFFFF", size=(1, 6), offset=(0, -8), rotate=0, visible=True),
    CrossHairAdvancedMode(color="#FFFFFFFF", size=(1, 6), offset=(0, 8), rotate=0, visible=True)
    ]

    def load_data(self, data):
        if "advanced" in data:
            data["advanced"] = list((CrossHairAdvancedMode(**item) for item in data["advanced"]))
            if len(data["advanced"]) < 5:
                data["advanced"].extend(CrossHairSetting.advanced[len(data["advanced"]):5])
        super(CrossHairSetting, self).load_data(data)

    def dump(self):
        data = {"mode": self.mode}
        if self.mode == 0:
            data["easy"] = self.easy.dump()
        else:
            data["advanced"] = [item.dump() for item in self.advanced]
        return data


class GlobalSetting(ClientSavableConfig):
    _KEY = "bjd_game_global_setting"
    _ISGLOBAL = True

    cross_hair = False
    persective_helper = False
    sprint_helper = True
    sprint_status = False
    fps_display = False
    speed_display = False
    hud_item_info_display = False
    chat_display = False
    chat_show = True
    sound_show = False
    horn_hide = False
    client_use = False
    def __init__(self):
        self.cross_hair = False
        self.persective_helper = False
        self.sprint_helper = True
        self.sprint_status = False
        self.fps_display = False
        self.speed_display = False
        self.hud_item_info_display = False
        self.chat_display = False
        self.chat_show = True
        self.sound_show = False
        self.horn_hide = False
        self.client_use = False


class GlobalPosition(ClientSavableConfig):
    _KEY = "bjd_game_global_setting_hud_position"
    _ISGLOBAL = True

    persective_helper = [0, 0]
    chat_display = [0, 0]
    sprint_helper = [0, 0]
    extra_hud_info = [0, 0]
    hud_item_info = [0, 0]
    client_use = [0, 0]
    def __init__(self):
        pass


class ResourceManager(object):
    __metaclass__ = Singleton
    def __init__(self):
        self.resource_configs = {}
        self.sorted_resource_configs = []
        self.enabled_resources = []
        self.disabled_resources = []
        self.more_resources = []
        self.limit = 1
        self._enabled_resourcepacks_backup = None

    @property
    def total_enabled(self):
        return len(self.enabled_resources)

    @property
    def total_disabled(self):
        return len(self.disabled_resources)

    @property
    def total_more(self):
        return len(self.more_resources)

    def make_backup(self):
        self._enabled_resourcepacks_backup = deepcopy(self.enabled_resources)

    @property
    def changed(self):
        return self._enabled_resourcepacks_backup != self.enabled_resources

    def load_resource_config(self, data):
        if "resources" not in data:
            return
        self.resource_configs.clear()
        del self.sorted_resource_configs[:]
        for resource in data["resources"]:
            if "id" in resource:
                rid = resource["id"]
                self.resource_configs[rid] = resource
                self.sorted_resource_configs.append(rid)

    def load_player_config(self, event):
        if "used_resources" in event:
            self.enabled_resources = list((i for i in event["used_resources"] if i in self.resource_configs))
        else:
            self.enabled_resources = []
        if "unlocked_resources" in event:
            self.disabled_resources = list((i for i in event["unlocked_resources"] if i in self.resource_configs and i not in self.enabled_resources))
        else:
            self.disabled_resources = []
        self.more_resources = list((i for i in self.sorted_resource_configs if i not in self.enabled_resources and i not in self.disabled_resources))
        self.limit = event.get("limit", 1)


class Config(ClientSavableConfig):
    __metaclass__ = Singleton
    KEY = "bjd_game_sound_config"
    ISGLOBAL = True

    ShowPosition = "右下"
    Fade = FADE
    ttl = TTL
    offsetX = 0
    offsetY = 0
    BgAlpha = 0.5
    def __init__(self):
        self.ShowPosition = "右下"
        self.Fade = FADE
        self.ttl = TTL
        self.offsetX = 0
        self.offsetY = 0
        self.BgAlpha = 0.5
        self.load()


UNKNOWSOUNDNAMETABLECONFIGNAME = "SoundScrollInfoCustomSoundTable"

player_custom_sound_config = {}
