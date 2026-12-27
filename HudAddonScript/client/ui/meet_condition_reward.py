# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from mod_log import logger
from HudAddonScript.util.common import catch

compFactory = clientApi.GetEngineCompFactory()
gameComp = compFactory.CreateGame(clientApi.GetLevelId())
ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
ScreenNode = clientApi.GetScreenNodeCls()
BASEPATH = "/variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel"
PAPER_DOLL_PATH = BASEPATH + "/content/right_content_panel/content/live_player/skin_viewer_panel/paper_doll_panel/paper_doll"
REWARDMENU_LANGUAGE_MAP = {
    "FIRSTCHARGE": {
    "menu_title": "首充奖励",
    "use_special_buttons": True,
    "special_info_button_text": lambda node: "已领取" if node.config["hasClaimed"] else "领取奖励" if node.config["canClaimed"] else "前往充值",
    "special_info_text": lambda node: node.config["chargeinfo"],
    "special_button_enabled": lambda node: True if not node.config["hasClaimed"] else False,
    "special_button_callback": lambda *args, **kwargs: None,
    "more_info_text": "购买 月卡 也可获得累计充值哟!",
    "more_info_button_text": "前往特惠",
    "more_button_enabled": True
    },
    "NEWBIELOGIN": {
    "menu_title": "新人七天登录豪华补给",
    "use_special_buttons": False,
    "special_info_button_text": lambda node: list((("已领取" if str(day + 1) in node.config["loginClaimInfo"] else "尚未完成") for day in range(len(node.config["rewards"])))),
    "special_info_text": lambda node: "",
    "special_button_enabled": lambda node: list(((False if str(day + 1) in node.config["loginClaimInfo"] else False) for day in range(len(node.config["rewards"])))),
    "special_button_callback": lambda node: node.module.GetLoginReward(node.selected_index) if node.module else False,
    "more_info_text": "",
    "more_info_button_text": "",
    "more_button_enabled": False
    }
    }

class meet_condition_reward(ScreenNode):
    @catch
    def __init__(self, namespace, name, param):
        super(meet_condition_reward, self).__init__(namespace, name, param)
        self.module = None
        self.menu_type = None
        self.config = None
        self.selected_index = 0
        self.playerId = clientApi.GetLocalPlayerId()
        self.cache = {}
        if param and isinstance(param, dict):
            self.module = param.get("module")
            self.menu_type = param.get("type")
            self.config = param.get("settings")

    def reload_ui(self, menu_type, config):
        if menu_type in REWARDMENU_LANGUAGE_MAP and self.config:
            self.menu_type = menu_type
            self.config = config
            self.build_cache()
            self.UpdateScreen()

    def build_cache(self):
        self.cache.clear()
        if "ultimate" in self.config and "extraInfo" in self.config["ultimate"] and "molang" in self.config["ultimate"]["extraInfo"]:
            molang = self.config["ultimate"]["extraInfo"]["molang"]
            for key in molang.keys():
                if not key.startswith("query.mod"):
                    newkey = "query.mod." + key
                    molang[newkey] = molang.pop(key)
            self.cache["molang"] = molang
        self.cache["menu_title"] = self.config["title"] if "title" in self.config else REWARDMENU_LANGUAGE_MAP[self.menu_type]["menu_title"]
        self.cache["info_text"] = "\n".join(self.config["description"]) if "description" in self.config else ""
        self.cache["details"] = []
        if "rewards" in self.config:
            for (index, reward) in enumerate(self.config["rewards"]):
                detail = {
    "navigation_text": reward.get("display", "第{}阶段".format(index + 1)),
    "detail_text": "\n".join(reward["description"]) if "description" in reward else ""
    }
                self.cache["details"].append(detail)
        self.cache["reward_total_size"] = len(self.cache["details"])
        self.cache["use_special_buttons"] = REWARDMENU_LANGUAGE_MAP[self.menu_type]["use_special_buttons"]
        self.cache["special_info_button_text"] = REWARDMENU_LANGUAGE_MAP[self.menu_type]["special_info_button_text"](self)
        self.cache["special_info_text"] = REWARDMENU_LANGUAGE_MAP[self.menu_type]["special_info_text"](self)
        self.cache["special_button_enabled"] = REWARDMENU_LANGUAGE_MAP[self.menu_type]["special_button_enabled"](self)
        self.cache["special_button_callback"] = REWARDMENU_LANGUAGE_MAP[self.menu_type]["special_button_callback"]
        self.cache["more_info_text"] = REWARDMENU_LANGUAGE_MAP[self.menu_type]["more_info_text"] if "more_info_text" in REWARDMENU_LANGUAGE_MAP[self.menu_type] else ""
        self.cache["more_info_button_text"] = REWARDMENU_LANGUAGE_MAP[self.menu_type]["more_info_button_text"] if "more_info_button_text" in REWARDMENU_LANGUAGE_MAP[self.menu_type] else ""
        self.cache["more_button_enabled"] = REWARDMENU_LANGUAGE_MAP[self.menu_type]["more_button_enabled"]

    @catch
    def Create(self):
        if self.menu_type not in REWARDMENU_LANGUAGE_MAP:
            logger.info("no such menu type " + self.menu_type)
            self.SetRemove()
            return
        if not self.config:
            logger.info("settings not found")
            self.SetRemove()
            return
        self.build_cache()
        if "molang" in self.cache:
            param = {"entity_id": self.playerId, "scale": 0.7, "render_depth": -50, "init_rot_y": 60, "molang_dict": self.cache["molang"]}
            control = self.GetBaseUIControl(PAPER_DOLL_PATH).asNeteasePaperDoll()
            control.RenderEntity(param)

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "left_navigation_toggle")
    def on_left_navigation_toggle_change(self, args):
        index = args["index"]
        state = args["state"]
        if state:
            self.selected_index = index

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.close_node")
    def cilck_close(self, args):
        self.SetRemove()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.special_button")
    def cilck_special_button(self, args):
        result = self.cache["special_button_callback"](self)
        if result is None:
            self.SetRemove()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.more_button")
    def cilck_more_button(self, args):
        if self.module:
            self.module.UseMore()
            self.SetRemove()

    @ViewBinder.binding(ViewBinder.BF_BindString, "#menu_title")
    def get_menu_title(self):
        return self.cache["menu_title"]

    @ViewBinder.binding(ViewBinder.BF_BindString, "#info_text")
    def get_info_text(self):
        return self.cache["info_text"]

    @ViewBinder.binding(ViewBinder.BF_BindString, "#detail_text")
    def get_detail_text(self):
        return self.cache["details"][self.selected_index]["detail_text"]

    @ViewBinder.binding(ViewBinder.BF_BindString, "#more_info_text")
    def get_more_info_text(self):
        return self.cache["more_info_text"]

    @ViewBinder.binding(ViewBinder.BF_BindString, "#more_info_button_text")
    def get_more_info_button_text(self):
        return self.cache["more_info_button_text"]

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#more_button_enabled")
    def get_more_button_enabled(self):
        return self.cache["more_button_enabled"]

    @ViewBinder.binding(ViewBinder.BF_BindString, "#special_info_text")
    def get_special_info_text(self):
        return self.cache["special_info_text"]

    @ViewBinder.binding(ViewBinder.BF_BindString, "#special_info_button_text")
    def get_special_info_button_text(self):
        if isinstance(self.cache["special_info_button_text"], str):
            return self.cache["special_info_button_text"]
        return self.cache["special_info_button_text"][self.selected_index]

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#special_button_enabled")
    def get_special_button_enabled(self):
        if isinstance(self.cache["special_button_enabled"], bool):
            return self.cache["special_button_enabled"]
        return self.cache["special_button_enabled"][self.selected_index]

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#use_special_buttons")
    def get_use_special_buttons(self):
        return self.cache["use_special_buttons"]

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#reward_total_size")
    def get_reward_total_size(self):
        return self.cache["reward_total_size"]

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "reward_item", "#navigation_text")
    def get_reward_title(self, index):
        return self.cache["details"][index]["navigation_text"]

    @ViewBinder.binding_collection(ViewBinder.BF_BindBool, "reward_item", "#toggle_selected")
    def get_toggle_selected(self, index):
        return index == self.selected_index
