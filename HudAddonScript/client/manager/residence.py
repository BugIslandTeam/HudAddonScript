# -*- coding: utf-8 -*-

import time
from datetime import datetime
from HudAddonScript.util.common import Singleton

class LocalPlayerManager(object):
    __metaclass__ = Singleton
    def __init__(self):
        self.player_list = []

    def update_playerlist(self, players):
        pl = set(self.player_list)
        for player in players:
            if player not in pl:
                self.player_list.append(player)

    def clear(self):
        del self.player_list[:]


class PlayerPermission(object):
    def __init__(self, name="", player="", flags=None):
        self.name = name
        self.player = player
        self.flags = {}
        if flags and isinstance(flags, dict):
            self.flags = flags
        self.flags_list = []
        self.total_flag_size = 0
        self.load_flags()

    def reload_config(self, config):
        if "name" in config:
            self.name = config["name"]
        if "player" in config:
            self.player = config["player"]
        if "flags" in config and isinstance(config["flags"], dict):
            self.flags = config["flags"]
            self.load_flags()

    def load_flags(self):
        for flag in self.flags:
            state = self.flags[flag]
            if state < 0:
                self.flags[flag] = None
                continue
            if state == 0:
                self.flags[flag] = False
                continue
            self.flags[flag] = True
        self.flags_list = sorted(self.flags.keys())
        self.total_flag_size = len(self.flags_list)


class Residence(object):
    def __init__(self, config, **kwargs):
        self.price = kwargs.get("price", 1.0)
        self.config = config
        self.name = "未知领地名"
        self.create_time = 0
        self.enter_message = ""
        self.leave_message = ""
        self.owner = ""
        self.flags = {}
        self.flags_list = []
        self.members = []
        self.tp_point = [0, 0, 0]
        self.loc1 = [0, 0, 0]
        self.loc2 = [0, 0, 0]
        self.info_text = "领地名"
        self.delete_title_text = "你确认要删除吗?"
        self.delete_info_text = "注意！当前操作无法被撤销。\n当你确认之后，你的领地将会被彻底删除!\n领地删除后，你的物资将不受任何保护！\n领地删除后，不会返还你创建时所消耗的货币！"
        self.init()

    def init(self, config=None):
        if config:
            self.config = config
        if "name" in self.config:
            self.name = self.config["name"]
        if "createTime" in self.config:
            self.create_time = self.config["createTime"] / 1000
        else:
            self.create_time = time.time()
        if "enterMessage" in self.config:
            self.enter_message = self.config["enterMessage"]
        if "leaveMessage" in self.config:
            self.leave_message = self.config["leaveMessage"]
        if "owner" in self.config:
            self.owner = self.config["owner"]
        if "flags" in self.config:
            self.flags = self.config["flags"]
            for flag in self.flags:
                state = self.flags[flag]
                if state < 0:
                    self.flags[flag] = None
                    continue
                if state == 0:
                    self.flags[flag] = False
                    continue
                self.flags[flag] = True
            self.flags_list = sorted(self.flags.keys())
        if "members" in self.config:
            self.members = self.config["members"]
        if "teleportLocation" in self.config:
            self.tp_point = self.config["teleportLocation"]
        if "lowLocation" in self.config:
            self.loc1 = self.config["lowLocation"]
        if "highLocLocation" in self.config:
            self.loc2 = self.config["highLocLocation"]
        self.info_text = "{} \n大小: {}\n价值: {}\n传送点: {}\n创建时间: {}".format(self.name, "{} x {} x {}".format(*self.size), "{:.0f}".format(((self.price * self.size[0]) * self.size[1]) * self.size[2]), "{},{},{}".format(*self.tp_point), datetime.fromtimestamp(self.create_time))
        self.delete_title_text = "你确认要删除 {} 吗?".format(self.name)
        self.delete_info_text = "注意！当前操作无法被撤销。\n当你确认之后，你的领地：{}，将会被彻底删除!\n领地删除后，你的物资将不受任何保护！\n领地删除后，不会返还你创建时所消耗的货币！".format(self.name)

    @property
    def size(self):
        return tuple(((abs(x2 - x1) + 1) for (x1, x2) in zip(self.loc2, self.loc1)))

    @property
    def managed_player_size(self):
        return len(self.members)

    @property
    def permission_size(self):
        return len(self.flags_list)


class ResidenceManager(object):
    __metaclass__ = Singleton
    def __init__(self):
        self.max_res = 1
        self.is_admin = False
        self.owned = []
        self.joined = {}
        self.lang = {}

    @property
    def total_owned(self):
        return len(self.owned)

    @property
    def max_own(self):
        total_owned = self.total_owned
        if self.max_res > total_owned:
            return self.max_res
        return total_owned

    @property
    def can_create_new(self):
        if self.is_admin or self.max_own > self.total_owned:
            return True
        return False

    def on_open_manage_ui(self):
        return sorted(self.joined.keys())
