# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from mod.common.minecraftEnum import ItemPosType
from HudAddonScript.client.manager.utils import get_durability_current_amount, get_stack_count, get_durability_total_amount
from HudAddonScript.client.settings.game_setting import GlobalSetting, GlobalPosition, CrossHairSetting
from HudAddonScript.util.common import catch
from .cross_hair_adjuster import CROSS_HAIR_PART_PATHS, get_color_from_str, CROSS_HAIR_LEFT_PATH, CROSS_HAIR_RIGHT_PATH, CROSS_HAIR_UP_PATH, CROSS_HAIR_DOWN_PATH, CROSS_HAIR_CENTER_POINT_PATH, CROSS_HAIR_BASE_PATH
from ..BaseScreenNode import BaseScreenNode
from ....config.modConfig import ModName, ClientSystemName

compFactory = clientApi.GetEngineCompFactory()
ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
ScreenNode = clientApi.GetScreenNodeCls()
queryVariableComp = compFactory.CreateQueryVariable(clientApi.GetLocalPlayerId())
playerViewComp = compFactory.CreatePlayerView(clientApi.GetLocalPlayerId())
playerComp = clientApi.GetEngineCompFactory().CreatePlayer(clientApi.GetLocalPlayerId())
playerActorComp = clientApi.GetEngineCompFactory().CreateActorMotion(clientApi.GetLocalPlayerId())
playerItemComp = compFactory.CreateItem(clientApi.GetLocalPlayerId())
gameComp = compFactory.CreateGame(clientApi.GetLevelId())
USE2_7_OR_HIGHER = hasattr(playerItemComp, "GetPlayerItem")

def resetComps():
    global queryVariableComp, playerViewComp, playerComp, playerActorComp, playerItemComp, gameComp, USE2_7_OR_HIGHER
    queryVariableComp = compFactory.CreateQueryVariable(clientApi.GetLocalPlayerId())
    playerViewComp = compFactory.CreatePlayerView(clientApi.GetLocalPlayerId())
    playerComp = clientApi.GetEngineCompFactory().CreatePlayer(clientApi.GetLocalPlayerId())
    playerActorComp = clientApi.GetEngineCompFactory().CreateActorMotion(clientApi.GetLocalPlayerId())
    playerItemComp = compFactory.CreateItem(clientApi.GetLocalPlayerId())
    gameComp = compFactory.CreateGame(clientApi.GetLevelId())
    USE2_7_OR_HIGHER = hasattr(playerItemComp, "GetPlayerItem")


BASEPATH = "/variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel"
CROSS_HAIR_PATH = BASEPATH + "/cross_hair"
CHANGE_PERSPECTIVE_BUTTON_PATH = BASEPATH + "/change_perspective"
CHAT_DISPLAY_BUTTON_PATH = BASEPATH + "/chat_display"
CHANGE_SPRINT_BUTTON_PATH = BASEPATH + "/change_sprint"
CLIENT_USE_BUTTON_PATH = BASEPATH + "/client_use"
PERSPECTIVE_TEXTURES = [
    "textures/netease/voice_trans/icon06@3x",
    "textures/netease/voice_trans/icon05@3x",
    "textures/netease/voice_trans/icon04@3x"
    ]
CHAT_DISPLAY_TEXTURES = ["textures/ui/icons/chat_off", "textures/ui/icons/chat_on"]
SPRINT_TEXTURES = ["textures/ui/sprint", "textures/ui/sprint_pressed"]
ARMOR_PART = ["helmet", "chest", "legs", "feet", "mainhand", "offhand"]
ARMOR_KEY = ["_helmet", "_chestplate", "_leggings", "_boots"]
CAN_USE_ITEMS = [
    "minecraft:egg",
    "minecraft:snowball",
    "minecraft:experience_bottle",
    "minecraft:ender_pearl",
    "minecraft:splash_potion",
    "minecraft:wind_charge",
    "minecraft:fire_charge",
    "minecraft:slime_ball",
    "minecraft:bed",
    "minecraft:magma_cream"
    ]
INFO_PATH_MAP = {
    "persective_helper": BASEPATH + "/change_perspective",
    "chat_display": BASEPATH + "/chat_display",
    "sprint_helper": BASEPATH + "/change_sprint",
    "client_use": BASEPATH + "/client_use",
    "extra_hud_info": BASEPATH + "/info_panel",
    "hud_item_info": BASEPATH + "/hud_item_info_panel"
    }

def isArmor(param):
    for key in ARMOR_KEY:
        if key in param:
            return True
    return False


class GameHelpersScreen(BaseScreenNode):
    ui_key = "game_helpers"
    screen_name = None
    SLICENUM = 0

    global_setting = GlobalSetting()
    global_position = GlobalPosition()
    cross_hair_setting = CrossHairSetting()
    @catch
    def __init__(self, namespace, name, param):
        super(GameHelpersScreen, self).__init__(namespace, name, param)
        self._client_system = None
        self.__cache_path_control = {}
        self._need_update = False
        self._inited = False
        self.module = None
        self.item_comp = None
        self.cache_persective = playerViewComp.GetPerspective() if playerViewComp.GetPerspective() != 2 else 0
        self._change_perspective_touching = False
        self._player_armor_cache = {}
        if param and isinstance(param, dict):
            self.module = param.get("module")

    def GetBaseUIControl(self, path):
        if path not in self.__cache_path_control:
            self.__cache_path_control[path] = super(GameHelpersScreen, self).GetBaseUIControl(path)
        return self.__cache_path_control[path]

    @property
    def current_perspective(self):
        return playerViewComp.GetPerspective()

    @current_perspective.setter
    def current_perspective(self, value):
        playerViewComp.SetPerspective(value)

    @catch
    def Create(self):
        resetComps()
        self.SLICENUM = len(self.screen_name.split(".")[1])
        self.SettingChangeCheck()
        self.initAnchor()
        self.initGlobalPosition()
        self.initCrossHair()
        self._inited = True
        self.AddButtonEventHandler(CHANGE_PERSPECTIVE_BUTTON_PATH, touch_down=self.on_change_perspective_touch_down, touch_up=self.on_change_perspective_touch_up, touch_cancel=self.on_change_perspective_touch_up)
        self.AddButtonEventHandler(CHANGE_SPRINT_BUTTON_PATH, touch_down=self.on_change_sprint_touch_down)
        self.AddButtonEventHandler(CLIENT_USE_BUTTON_PATH, touch_down=self.on_client_use_touch_down)
        self.AddButtonEventHandler(CHAT_DISPLAY_BUTTON_PATH, touch_down=self.on_chat_display_touch_down)
        clientApi.SetHudChatStackVisible(self.global_setting.chat_show)

    def initCrossHair(self):
        if self.cross_hair_setting.mode:
            for (index, path) in enumerate(CROSS_HAIR_PART_PATHS):
                control = self.GetBaseUIControl(path)
                image = control.asImage()
                point = image.GetGlobalRotatePoint()
                image.RotateAround(point, 0)
                image.SetRotatePivot((0.5, 0.5))
                control.SetAnchorTo("center")
                config = self.cross_hair_setting.advanced[index]
                try:
                    color = get_color_from_str(config.color)
                except ValueError:
                    color = (1.0, 1.0, 1.0, 1.0)
                image.SetSpriteColor(tuple(color[:3]))
                control.SetAlpha(color[3])
                control.SetFullSize("x", {"absoluteValue": config.size[0]})
                control.SetFullSize("y", {"absoluteValue": config.size[1]})
                control.SetFullPosition("x", {"absoluteValue": config.offset[0]})
                control.SetFullPosition("y", {"absoluteValue": config.offset[1]})
                image.Rotate(config.rotate)
                control.SetVisible(config.visible)
        else:
            self.GetBaseUIControl(CROSS_HAIR_LEFT_PATH).SetVisible(True)
            self.GetBaseUIControl(CROSS_HAIR_RIGHT_PATH).SetVisible(True)
            self.GetBaseUIControl(CROSS_HAIR_UP_PATH).SetVisible(True)
            self.GetBaseUIControl(CROSS_HAIR_DOWN_PATH).SetVisible(True)
            self.GetBaseUIControl(CROSS_HAIR_LEFT_PATH).SetAnchorTo("right_middle")
            self.GetBaseUIControl(CROSS_HAIR_RIGHT_PATH).SetAnchorTo("left_middle")
            self.GetBaseUIControl(CROSS_HAIR_UP_PATH).SetAnchorTo("bottom_middle")
            self.GetBaseUIControl(CROSS_HAIR_DOWN_PATH).SetAnchorTo("top_middle")
            self.GetBaseUIControl(CROSS_HAIR_LEFT_PATH).SetFullPosition("y", {"absoluteValue": 0})
            self.GetBaseUIControl(CROSS_HAIR_RIGHT_PATH).SetFullPosition("y", {"absoluteValue": 0})
            self.GetBaseUIControl(CROSS_HAIR_UP_PATH).SetFullPosition("x", {"absoluteValue": 0})
            self.GetBaseUIControl(CROSS_HAIR_DOWN_PATH).SetFullPosition("x", {"absoluteValue": 0})
            self.GetBaseUIControl(CROSS_HAIR_LEFT_PATH).asImage().Rotate(0)
            self.GetBaseUIControl(CROSS_HAIR_RIGHT_PATH).asImage().Rotate(0)
            self.GetBaseUIControl(CROSS_HAIR_UP_PATH).asImage().Rotate(0)
            self.GetBaseUIControl(CROSS_HAIR_DOWN_PATH).asImage().Rotate(0)
            try:
                final_color = get_color_from_str(self.cross_hair_setting.easy.color)
            except ValueError:
                final_color = (1.0, 1.0, 1.0, 1.0)
            color = tuple(final_color[:3])
            alpha = final_color[3]
            for path in CROSS_HAIR_PART_PATHS:
                control = self.GetBaseUIControl(path)
                control.asImage().SetSpriteColor(color)
                control.SetAlpha(alpha)
            self.GetBaseUIControl(CROSS_HAIR_LEFT_PATH).SetFullSize("x", {"absoluteValue": self.cross_hair_setting.easy.length})
            self.GetBaseUIControl(CROSS_HAIR_RIGHT_PATH).SetFullSize("x", {"absoluteValue": self.cross_hair_setting.easy.length})
            self.GetBaseUIControl(CROSS_HAIR_UP_PATH).SetFullSize("y", {"absoluteValue": self.cross_hair_setting.easy.length})
            self.GetBaseUIControl(CROSS_HAIR_DOWN_PATH).SetFullSize("y", {"absoluteValue": self.cross_hair_setting.easy.length})
            self.GetBaseUIControl(CROSS_HAIR_CENTER_POINT_PATH).SetFullSize("x", {"absoluteValue": self.cross_hair_setting.easy.width})
            self.GetBaseUIControl(CROSS_HAIR_CENTER_POINT_PATH).SetFullSize("y", {"absoluteValue": self.cross_hair_setting.easy.width})
            self.GetBaseUIControl(CROSS_HAIR_LEFT_PATH).SetFullSize("y", {"absoluteValue": self.cross_hair_setting.easy.width})
            self.GetBaseUIControl(CROSS_HAIR_RIGHT_PATH).SetFullSize("y", {"absoluteValue": self.cross_hair_setting.easy.width})
            self.GetBaseUIControl(CROSS_HAIR_UP_PATH).SetFullSize("x", {"absoluteValue": self.cross_hair_setting.easy.width})
            self.GetBaseUIControl(CROSS_HAIR_DOWN_PATH).SetFullSize("x", {"absoluteValue": self.cross_hair_setting.easy.width})
            self.GetBaseUIControl(CROSS_HAIR_LEFT_PATH).SetFullPosition("x", {"absoluteValue": -self.cross_hair_setting.easy.space})
            self.GetBaseUIControl(CROSS_HAIR_RIGHT_PATH).SetFullPosition("x", {"absoluteValue": self.cross_hair_setting.easy.space})
            self.GetBaseUIControl(CROSS_HAIR_UP_PATH).SetFullPosition("y", {"absoluteValue": -self.cross_hair_setting.easy.space})
            self.GetBaseUIControl(CROSS_HAIR_DOWN_PATH).SetFullPosition("y", {"absoluteValue": self.cross_hair_setting.easy.space})
            position = self.GetBaseUIControl(CROSS_HAIR_BASE_PATH).GetGlobalPosition()
            center_pos = (position[0] + 3.5, position[1] + 3.5)
            self.GetBaseUIControl(CROSS_HAIR_CENTER_POINT_PATH).asImage().Rotate(self.cross_hair_setting.easy.rotate)
            self.GetBaseUIControl(CROSS_HAIR_LEFT_PATH).asImage().RotateAround(center_pos, self.cross_hair_setting.easy.rotate)
            self.GetBaseUIControl(CROSS_HAIR_RIGHT_PATH).asImage().RotateAround(center_pos, self.cross_hair_setting.easy.rotate)
            self.GetBaseUIControl(CROSS_HAIR_UP_PATH).asImage().RotateAround(center_pos, self.cross_hair_setting.easy.rotate)
            self.GetBaseUIControl(CROSS_HAIR_DOWN_PATH).asImage().RotateAround(center_pos, self.cross_hair_setting.easy.rotate)
            self.GetBaseUIControl(CROSS_HAIR_CENTER_POINT_PATH).SetVisible(self.cross_hair_setting.easy.center)

    def SettingChangeCheck(self):
        if self.global_setting.hud_item_info_display and USE2_7_OR_HIGHER:
            armors = playerItemComp.GetPlayerAllItems(ItemPosType.ARMOR, getUserData=True)
            for (slot, item) in enumerate(armors):
                self._player_armor_cache[slot] = item
                self.SetUIItem(slot, item)
            item = playerItemComp.GetPlayerItem(ItemPosType.CARRIED, 0, getUserData=True)
            self._player_armor_cache[4] = item
            self.SetUIItem(4, item)
            item = playerItemComp.GetPlayerItem(ItemPosType.OFFHAND, 0, getUserData=True)
            self._player_armor_cache[5] = item
            self.SetUIItem(5, item)

    def initAnchor(self):
        for key in INFO_PATH_MAP:
            path = INFO_PATH_MAP[key]
            control = self.GetBaseUIControl(path)
            pos = control.GetPosition()
            control.SetAnchorFrom("top_left")
            control.SetAnchorTo("top_left")
            control.SetFullPosition("x", {"absoluteValue": pos[0]})
            control.SetFullPosition("y", {"absoluteValue": pos[1]})

    def initGlobalPosition(self):
        for key in INFO_PATH_MAP:
            path = INFO_PATH_MAP[key]
            if key in self.global_position.__dict__:
                self.SetPos(path, getattr(self.global_position, key))

    def SetPos(self, path, pos):
        control = self.GetBaseUIControl(path)
        control.SetFullPosition("x", {"absoluteValue": pos[0]})
        control.SetFullPosition("y", {"absoluteValue": pos[1]})

    def checkOffHand(self):
        if USE2_7_OR_HIGHER:
            offhand_item = playerItemComp.GetPlayerItem(ItemPosType.OFFHAND, 0, getUserData=True)
            self._player_armor_cache[5] = offhand_item
            self.SetUIItem(5, offhand_item)
            self.UpdateNode()

    def setMainHand(self, item):
        self._player_armor_cache[4] = item
        self.SetUIItem(4, item)
        self.UpdateNode()

    def SetUIItem(self, part, item):
        path = BASEPATH + "/hud_item_info_panel/" + ARMOR_PART[part] + "/item/item_renderer"
        control = self.GetBaseUIControl(path)
        if control:
            if item:
                name = item["newItemName"]
                aux = item.get("newAuxValue", 0)
                has_ench = False
                if ("enchantData" in item and item["enchantData"]) or ("modEnchantData" in item and item["modEnchantData"]):
                    has_ench = True
                userData = item.get("userData")
                if userData and "ench" in userData and userData["ench"]:
                    has_ench = True
                control.asItemRenderer().SetUiItem(name, aux, isEnchanted=has_ench, userData=userData)
            else:
                control.asItemRenderer().SetUiItem("minecraft:air", 0)
                self.SetBindInt(path, "#item_id_aux", 0)

    def UpdateNode(self):
        self._need_update = True

    def Update(self):
        if not self._inited:
            return
        if USE2_7_OR_HIGHER and self.global_setting.hud_item_info_display:
            armors = playerItemComp.GetPlayerAllItems(ItemPosType.ARMOR, getUserData=True)
            for (slot, item) in enumerate(armors):
                if slot not in self._player_armor_cache:
                    self._player_armor_cache[slot] = item
                    continue
                if item == self._player_armor_cache[slot]:
                    continue
                self._player_armor_cache[slot] = item
                self.SetUIItem(slot, item)
                self.UpdateNode()
        if self._need_update:
            self._need_update = False
            self.UpdateScreen()

    def AddButtonEventHandler(self, path, touch_down=None, touch_up=None, touch_cancel=None, **kwargs):
        buttonUIControl = self.GetBaseUIControl(path).asButton()
        param = {"isSwallow": True}
        param.update(kwargs)
        buttonUIControl.AddTouchEventParams(param)
        if touch_up:
            buttonUIControl.SetButtonTouchUpCallback(touch_up)
        if touch_down:
            buttonUIControl.SetButtonTouchDownCallback(touch_down)
        if touch_cancel:
            buttonUIControl.SetButtonTouchCancelCallback(touch_cancel)

    def on_change_perspective_touch_down(self, args=None):
        if self.global_setting.persective_helper:
            self.cache_persective = playerViewComp.GetPerspective() if playerViewComp.GetPerspective() != 2 else 0
            self._change_perspective_touching = True
            self.current_perspective = 2
        else:
            perspective = playerViewComp.GetPerspective()
            self.current_perspective = perspective + 1 if perspective < 2 else 0

    def on_change_perspective_touch_up(self, args=None):
        self.release_change_perspective()

    def release_change_perspective(self):
        if not self._change_perspective_touching:
            return
        self._change_perspective_touching = False
        self.current_perspective = self.cache_persective

    def on_change_sprint_touch_down(self, args=None):
        self.global_setting.sprint_status = not self.global_setting.sprint_status
        if not self.global_setting.sprint_status:
            if not playerComp.isSneaking():
                playerComp.setMoving()

    def on_client_use_touch_down(self, args=None):
        if not self.item_comp:
            self.item_comp = clientApi.GetEngineCompFactory().CreateItem(clientApi.GetLocalPlayerId())
        carriedData = self.item_comp.GetCarriedItem()
        if carriedData is not None and (carriedData["newItemName"] in CAN_USE_ITEMS or isArmor(carriedData["newItemName"])):
            self.client_system.NotifyToServer("PlayerClientUseEvent", {})

    @property
    def client_system(self):
        if self._client_system is None:
            self._client_system = clientApi.GetSystem(ModName, ClientSystemName)
        return self._client_system

    def on_chat_display_touch_down(self, args=None):
        self.global_setting.chat_show = not self.global_setting.chat_show
        clientApi.SetHudChatStackVisible(self.global_setting.chat_show)

    def resetControlState(self):
        if not playerComp.isSneaking() and self.global_setting.sprint_status and not playerComp.isSprinting():
            playerComp.setSprinting()

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#chat_display_visible")
    def get_chat_display_visible(self):
        return self.global_setting.chat_display

    @ViewBinder.binding(ViewBinder.BF_BindString, "#texture_chat_display")
    def get_texture_chat_display(self):
        if self.global_setting.chat_show:
            return CHAT_DISPLAY_TEXTURES[1]
        return CHAT_DISPLAY_TEXTURES[0]

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#change_sprint_visible")
    def get_change_sprint_visible(self):
        return self.global_setting.sprint_helper

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#client_use_visible")
    def get_client_use_visible(self):
        return self.global_setting.client_use

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#cross_hair_visible")
    def get_cross_hair_visible(self):
        return self.global_setting.cross_hair

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#fps_display_visible")
    def get_fps_display_visible(self):
        return self.global_setting.fps_display

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#speed_display_visible")
    def get_speed_display_visible(self):
        return self.global_setting.speed_display

    @ViewBinder.binding(ViewBinder.BF_BindString, "#fps_display_text")
    def get_fps_display_text(self):
        return "FPS:{:.0f}".format(gameComp.GetFps())

    @ViewBinder.binding(ViewBinder.BF_BindString, "#speed_display_text")
    def get_speed_display_text(self):
        return "{:.1f} m/s".format(queryVariableComp.GetMolangValue("query.ground_speed"))

    @ViewBinder.binding(ViewBinder.BF_BindString, "#texture_perspective")
    def get_texture_perspective(self):
        return PERSPECTIVE_TEXTURES[self.current_perspective]

    @ViewBinder.binding(ViewBinder.BF_BindString, "#texture_sprint")
    def get_texture_sprint(self):
        if self.global_setting.sprint_status:
            return SPRINT_TEXTURES[1]
        return SPRINT_TEXTURES[self.global_setting.sprint_status]

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#hud_item_info_display_visible")
    def get_hud_item_info_display_visible(self):
        return self.global_setting.hud_item_info_display

    def get_item_dura_by_item(self, item):
        left = get_durability_current_amount(item)
        if left > 0:
            return str(left)
        return ""

    @ViewBinder.binding(ViewBinder.BF_BindString, "#hud_item_info_helmet_item_info")
    def get_helmet_item_duration(self):
        item = self._player_armor_cache.get(0)
        return self.get_item_dura_by_item(item)

    @ViewBinder.binding(ViewBinder.BF_BindString, "#hud_item_info_chest_item_info")
    def get_chest_item_duration(self):
        item = self._player_armor_cache.get(1)
        return self.get_item_dura_by_item(item)

    @ViewBinder.binding(ViewBinder.BF_BindString, "#hud_item_info_legs_item_info")
    def get_legs_item_duration(self):
        item = self._player_armor_cache.get(2)
        return self.get_item_dura_by_item(item)

    @ViewBinder.binding(ViewBinder.BF_BindString, "#hud_item_info_feet_item_info")
    def get_feet_item_duration(self):
        item = self._player_armor_cache.get(3)
        return self.get_item_dura_by_item(item)

    @ViewBinder.binding(ViewBinder.BF_BindString, "#hud_item_info_mainhand_item_info")
    def get_mainhand_item_duration(self):
        item = self._player_armor_cache.get(4)
        return self.get_item_dura_by_item(item)

    @ViewBinder.binding(ViewBinder.BF_BindString, "#hud_item_info_offhand_item_info")
    def get_offhand_item_duration(self):
        item = self._player_armor_cache.get(5)
        return self.get_item_dura_by_item(item)

    def get_color_by_item(self, item):
        total = get_durability_total_amount(item)
        if total > 0:
            left = get_durability_current_amount(item)
            if left <= 1:
                return (1.0, 0.0, 0.0, 1.0)
            if total > 100 and left < (total / 10):
                return (1.0, 0.0, 0.0, 1.0)
            if total > left:
                return (0.0, 1.0, 0.0, 1.0)
        return (1.0, 1.0, 1.0, 1.0)

    @ViewBinder.binding(ViewBinder.BF_BindColor, "#hud_item_info_helmet_item_info_color")
    def get_helmet_duration_color(self):
        item = self._player_armor_cache.get(0)
        return self.get_color_by_item(item)

    @ViewBinder.binding(ViewBinder.BF_BindColor, "#hud_item_info_chest_item_info_color")
    def get_chest_duration_color(self):
        item = self._player_armor_cache.get(1)
        return self.get_color_by_item(item)

    @ViewBinder.binding(ViewBinder.BF_BindColor, "#hud_item_info_legs_item_info_color")
    def get_legs_duration_color(self):
        item = self._player_armor_cache.get(2)
        return self.get_color_by_item(item)

    @ViewBinder.binding(ViewBinder.BF_BindColor, "#hud_item_info_feet_item_info_color")
    def get_feet_duration_color(self):
        item = self._player_armor_cache.get(3)
        return self.get_color_by_item(item)

    @ViewBinder.binding(ViewBinder.BF_BindColor, "#hud_item_info_mainhand_item_info_color")
    def get_mainhand_duration_color(self):
        item = self._player_armor_cache.get(4)
        return self.get_color_by_item(item)

    @ViewBinder.binding(ViewBinder.BF_BindColor, "#hud_item_info_offhand_item_info_color")
    def get_offhand_duration_color(self):
        item = self._player_armor_cache.get(5)
        return self.get_color_by_item(item)

    @ViewBinder.binding(ViewBinder.BF_BindString, "#hud_item_info_helmet_inventory_stack_count")
    def get_helmet_stack_count(self):
        item = self._player_armor_cache.get(0)
        return get_stack_count(item)

    @ViewBinder.binding(ViewBinder.BF_BindString, "#hud_item_info_chest_inventory_stack_count")
    def get_chest_stack_count(self):
        item = self._player_armor_cache.get(1)
        return get_stack_count(item)

    @ViewBinder.binding(ViewBinder.BF_BindString, "#hud_item_info_legs_inventory_stack_count")
    def get_legs_stack_count(self):
        item = self._player_armor_cache.get(2)
        return get_stack_count(item)

    @ViewBinder.binding(ViewBinder.BF_BindString, "#hud_item_info_feet_inventory_stack_count")
    def get_feet_stack_count(self):
        item = self._player_armor_cache.get(3)
        return get_stack_count(item)

    @ViewBinder.binding(ViewBinder.BF_BindString, "#hud_item_info_mainhand_inventory_stack_count")
    def get_mainhand_stack_count(self):
        item = self._player_armor_cache.get(4)
        return get_stack_count(item)

    @ViewBinder.binding(ViewBinder.BF_BindString, "#hud_item_info_offhand_inventory_stack_count")
    def get_offhand_stack_count(self):
        item = self._player_armor_cache.get(5)
        return get_stack_count(item)
