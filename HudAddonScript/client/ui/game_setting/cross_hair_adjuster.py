# -*- coding: utf-8 -*-

import math
from HudAddonScript.config.modConfig import ModName
from ..BaseScreenNode import BaseScreenNode, ViewBinder, ViewRequest, BASEPATH, compFactory, clientApi
from ...settings.game_setting import CrossHairSetting

playerViewComp = compFactory.CreatePlayerView(clientApi.GetLevelId())
DRAG_COLOR_PICKER_BOARD = BASEPATH + "/adjuster_right/root_panel/color/color_picking_panel/color_picking/dragging_panel"
COLOR_PICKER_PATH = DRAG_COLOR_PICKER_BOARD + "/drag_panel"
CROSS_HAIR_BASE_PATH = BASEPATH + "/cross_hair"
CROSS_HAIR_CENTER_POINT_PATH = CROSS_HAIR_BASE_PATH + "/center"
CROSS_HAIR_LEFT_PATH = CROSS_HAIR_BASE_PATH + "/left"
CROSS_HAIR_RIGHT_PATH = CROSS_HAIR_BASE_PATH + "/right"
CROSS_HAIR_UP_PATH = CROSS_HAIR_BASE_PATH + "/up"
CROSS_HAIR_DOWN_PATH = CROSS_HAIR_BASE_PATH + "/down"
CROSS_HAIR_PART_NAMES = ["中心", "左", "右", "上", "下"]
CROSS_HAIR_PART_PATHS = [CROSS_HAIR_CENTER_POINT_PATH, CROSS_HAIR_LEFT_PATH, CROSS_HAIR_RIGHT_PATH, CROSS_HAIR_UP_PATH, CROSS_HAIR_DOWN_PATH]
RED_DOWN_SLICE = 1 / 6.0
RED_ZERO_SLICE = 1 / 3.0
GREEN_DOWN_SLICE = 1 / 2.0
GREEN_ZERO_SLICE = 2 / 3.0
BLUE_DOWN_SLICE = 5 / 6.0
SCREEN_SLICE = len("cross_hair_adjuster_screen")

def get_rgba_text(*colors):
    return "".join(("{:02X}".format(int(color * 255)) for color in colors))


def get_color_from_str(rgb):
    if rgb.startswith("#"):
        rgb = rgb[1:]
    color_length = len(rgb)
    if color_length == 3:
        return (int(rgb[0:1], 16) / 15.0, int(rgb[1:2], 16) / 15.0, int(rgb[2:3], 16) / 15.0, 1.0)
    if color_length == 4:
        return (int(rgb[0:1], 16) / 15.0, int(rgb[1:2], 16) / 15.0, int(rgb[2:3], 16) / 15.0, int(rgb[3:4], 16) / 15.0)
    if len(rgb) >= 6:
        if len(rgb) >= 8:
            return (int(rgb[:2], 16) / 255.0, int(rgb[2:4], 16) / 255.0, int(rgb[4:6], 16) / 255.0, int(rgb[6:8], 16) / 255.0)
        return (int(rgb[:2], 16) / 255.0, int(rgb[2:4], 16) / 255.0, int(rgb[4:6], 16) / 255.0, 1.0)


def get_main_color_from_float(rbg_float, alpha=1.0):
    if rbg_float <= RED_DOWN_SLICE:
        return (1.0, rbg_float * 6, 0.0, alpha)
    if rbg_float <= RED_ZERO_SLICE:
        return (2.0 - (rbg_float * 6), 1.0, 0.0, alpha)
    if rbg_float <= GREEN_DOWN_SLICE:
        return (0.0, 1.0, (rbg_float * 6) - 2, alpha)
    if rbg_float <= GREEN_ZERO_SLICE:
        return (0.0, 4.0 - (rbg_float * 6), 1.0, alpha)
    if rbg_float <= BLUE_DOWN_SLICE:
        return ((rbg_float * 6) - 4, 0.0, 1.0, alpha)
    return (1.0, 0.0, 6 - (rbg_float * 6), alpha)


def get_float_from_main_color(r, g, b, *args):
    if r == 1.0:
        if g == 0:
            return 1 - (b / 6.0)
        return g / 6.0
    elif g == 1:
        if r == 0:
            return (b + 2) / 6.0
        return (2 - r) / 6.0
    else:
        if r == 0:
            return (4 - g) / 6.0
        return (r + 4) / 6.0


def clamp(value, min_value, max_value):
    if value < min_value:
        return min_value
    if value > max_value:
        return max_value
    return value


def get_slider_value(value, min_value, max_value):
    return clamp((value - min_value) / float(max_value - min_value), 0, 1)


def set_slider_value(value, min_value, max_value):
    return type(min_value)((clamp(value, 0, 1) * (max_value - min_value)) + min_value)


class CrossHairAdjusterScreen(BaseScreenNode):
    ui_key = "cross_hair_adjuster"
    setting = CrossHairSetting()
    def __init__(self, namespace, name, param):
        super(CrossHairAdjusterScreen, self).__init__(namespace, name, param)
        self.__cache_path_control = {}
        self._touch_down_dragging_path = None
        self._advanced_mode = False
        self._selected_part = 0
        self._cross_hair_rbg_float = 0.0
        self._main_color = (1.0, 0.0, 0.0, 1.0)
        self._cross_hair_rbg_alpha = 1.0
        self._touch_position = (0.0, 0.0)
        self._picker_color = (1.0, 1.0, 1.0, 1.0)
        self._final_color = (1.0, 1.0, 1.0, 1.0)
        self._color_text = self.get_color_text()
        self._cross_hair_length = 6
        self._cross_hair_width = 1
        self._cross_hair_space = 5
        self._cross_hair_rotate = 0
        self._cross_hair_offset_x = 0
        self._cross_hair_offset_y = 0
        self._cross_hair_center_point_visible = True

    def Create(self):
        self.init_config()
        self.UpdateScreen()

    def init_config(self):
        self._advanced_mode = self.setting.mode
        self.on_set_advanced_mode()

    def GetBaseUIControl(self, path):
        if path not in self.__cache_path_control:
            self.__cache_path_control[path] = super(CrossHairAdjusterScreen, self).GetBaseUIControl(path)
        return self.__cache_path_control[path]

    @property
    def using_touch(self):
        return playerViewComp.GetToggleOption("INPUT_MODE") == 1

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "cross_hair_adjuster.exit")
    def on_exit_binding(self, args):
        self.SetRemove()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "cross_hair_adjuster.reset_button")
    def on_reset_button_binding(self, args):
        self.setting.reset()
        self.init_config()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "cross_hair_adjuster.save_button")
    def on_save_button_binding(self, args):
        if self._advanced_mode:
            self.save_current_part()
        else:
            self.save_easy_mode()
        self.setting.save()
        node = clientApi.GetUI(ModName, "game_helpers")
        if node:
            node.initCrossHair()

    @property
    def advanced_mode(self):
        return self._advanced_mode

    def on_set_advanced_mode(self):
        if not self._advanced_mode:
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
                final_color = get_color_from_str(self.setting.easy.color)
            except ValueError:
                final_color = (1.0, 1.0, 1.0, 1.0)
            color = tuple(final_color[:3])
            alpha = final_color[3]
            for path in CROSS_HAIR_PART_PATHS:
                control = self.GetBaseUIControl(path)
                control.asImage().SetSpriteColor(color)
                control.SetAlpha(alpha)
            self.set_final_color_from_edit(final_color)
            self._cross_hair_length = self.setting.easy.length
            self.on_set_cross_hair_length()
            self._cross_hair_width = self.setting.easy.width
            self.on_set_cross_hair_width()
            self._cross_hair_space = self.setting.easy.space
            self.on_set_cross_hair_space()
            self._cross_hair_rotate = self.setting.easy.rotate
            self.on_set_cross_hair_rotate()
            self._cross_hair_center_point_visible = self.setting.easy.center
            self.on_set_cross_hair_center_point_visible()
        else:
            for (index, path) in enumerate(CROSS_HAIR_PART_PATHS):
                control = self.GetBaseUIControl(path)
                image = control.asImage()
                point = image.GetGlobalRotatePoint()
                image.RotateAround(point, 0)
                image.SetRotatePivot((0.5, 0.5))
                control.SetAnchorTo("center")
                config = self.setting.advanced[index]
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
            self.on_set_selected_part()

    @advanced_mode.setter
    def advanced_mode(self, value):
        if value != self._advanced_mode:
            if self._advanced_mode:
                self.save_current_part()
                self._selected_part = 0
            else:
                self.save_easy_mode()
            self._advanced_mode = value
            self.setting.mode = int(self._advanced_mode)
            self.on_set_advanced_mode()

    @property
    def cross_hair_length(self):
        return self._cross_hair_length - 1

    def on_set_cross_hair_length(self):
        if self._advanced_mode:
            self.GetBaseUIControl(self.current_selected_path).SetFullSize("x", {"absoluteValue": self._cross_hair_length})
        else:
            self.GetBaseUIControl(CROSS_HAIR_LEFT_PATH).SetFullSize("x", {"absoluteValue": self._cross_hair_length})
            self.GetBaseUIControl(CROSS_HAIR_RIGHT_PATH).SetFullSize("x", {"absoluteValue": self._cross_hair_length})
            self.GetBaseUIControl(CROSS_HAIR_UP_PATH).SetFullSize("y", {"absoluteValue": self._cross_hair_length})
            self.GetBaseUIControl(CROSS_HAIR_DOWN_PATH).SetFullSize("y", {"absoluteValue": self._cross_hair_length})

    @cross_hair_length.setter
    def cross_hair_length(self, value):
        real_value = int(value) + 1
        if real_value != self._cross_hair_length:
            self._cross_hair_length = real_value
            self.on_set_cross_hair_length()

    @property
    def cross_hair_width(self):
        return self._cross_hair_width - 1

    def on_set_cross_hair_width(self):
        if self._advanced_mode:
            self.GetBaseUIControl(self.current_selected_path).SetFullSize("y", {"absoluteValue": self._cross_hair_width})
        else:
            self.GetBaseUIControl(CROSS_HAIR_CENTER_POINT_PATH).SetFullSize("x", {"absoluteValue": self._cross_hair_width})
            self.GetBaseUIControl(CROSS_HAIR_CENTER_POINT_PATH).SetFullSize("y", {"absoluteValue": self._cross_hair_width})
            self.GetBaseUIControl(CROSS_HAIR_LEFT_PATH).SetFullSize("y", {"absoluteValue": self._cross_hair_width})
            self.GetBaseUIControl(CROSS_HAIR_RIGHT_PATH).SetFullSize("y", {"absoluteValue": self._cross_hair_width})
            self.GetBaseUIControl(CROSS_HAIR_UP_PATH).SetFullSize("x", {"absoluteValue": self._cross_hair_width})
            self.GetBaseUIControl(CROSS_HAIR_DOWN_PATH).SetFullSize("x", {"absoluteValue": self._cross_hair_width})

    @cross_hair_width.setter
    def cross_hair_width(self, value):
        real_value = int(value) + 1
        if real_value != self._cross_hair_width:
            self._cross_hair_width = real_value
            self.on_set_cross_hair_width()

    @property
    def cross_hair_space(self):
        return self._cross_hair_space

    def on_set_cross_hair_space(self):
        if not self._advanced_mode:
            self.GetBaseUIControl(CROSS_HAIR_LEFT_PATH).SetFullPosition("x", {"absoluteValue": -self._cross_hair_space})
            self.GetBaseUIControl(CROSS_HAIR_RIGHT_PATH).SetFullPosition("x", {"absoluteValue": self._cross_hair_space})
            self.GetBaseUIControl(CROSS_HAIR_UP_PATH).SetFullPosition("y", {"absoluteValue": -self._cross_hair_space})
            self.GetBaseUIControl(CROSS_HAIR_DOWN_PATH).SetFullPosition("y", {"absoluteValue": self._cross_hair_space})

    @cross_hair_space.setter
    def cross_hair_space(self, value):
        real_value = int(value)
        if real_value != self._cross_hair_space:
            self._cross_hair_space = real_value
            self.on_set_cross_hair_space()

    @property
    def cross_hair_rotate(self):
        return self._cross_hair_rotate

    def on_set_cross_hair_rotate(self):
        if self._advanced_mode:
            self.GetBaseUIControl(self.current_selected_path).asImage().Rotate(self._cross_hair_rotate)
        else:
            position = self.GetBaseUIControl(CROSS_HAIR_BASE_PATH).GetGlobalPosition()
            center_pos = (position[0] + 3.5, position[1] + 3.5)
            self.GetBaseUIControl(CROSS_HAIR_CENTER_POINT_PATH).asImage().Rotate(self._cross_hair_rotate)
            self.GetBaseUIControl(CROSS_HAIR_LEFT_PATH).asImage().RotateAround(center_pos, self._cross_hair_rotate)
            self.GetBaseUIControl(CROSS_HAIR_RIGHT_PATH).asImage().RotateAround(center_pos, self._cross_hair_rotate)
            self.GetBaseUIControl(CROSS_HAIR_UP_PATH).asImage().RotateAround(center_pos, self._cross_hair_rotate)
            self.GetBaseUIControl(CROSS_HAIR_DOWN_PATH).asImage().RotateAround(center_pos, self._cross_hair_rotate)

    @cross_hair_rotate.setter
    def cross_hair_rotate(self, value):
        real_value = int(value)
        if real_value != self._cross_hair_rotate:
            self._cross_hair_rotate = real_value
            self.on_set_cross_hair_rotate()

    @property
    def cross_hair_offset_x(self):
        return self._cross_hair_offset_x + 100

    def on_set_cross_hair_offset_x(self):
        self.GetBaseUIControl(self.current_selected_path).SetFullPosition("x", {"absoluteValue": self._cross_hair_offset_x})

    @cross_hair_offset_x.setter
    def cross_hair_offset_x(self, value):
        real_value = int(value) - 100
        if real_value != self._cross_hair_offset_x:
            self._cross_hair_offset_x = real_value
            self.on_set_cross_hair_offset_x()

    @property
    def cross_hair_offset_y(self):
        return self._cross_hair_offset_y + 100

    def on_set_cross_hair_offset_y(self):
        self.GetBaseUIControl(self.current_selected_path).SetFullPosition("y", {"absoluteValue": self._cross_hair_offset_y})

    @cross_hair_offset_y.setter
    def cross_hair_offset_y(self, value):
        real_value = int(value) - 100
        if real_value != self._cross_hair_offset_y:
            self._cross_hair_offset_y = real_value
            self.on_set_cross_hair_offset_y()

    @property
    def selected_part(self):
        return self._selected_part

    @property
    def current_selected_path(self):
        return CROSS_HAIR_PART_PATHS[self._selected_part]

    def on_set_selected_part(self):
        config = self.setting.advanced[self._selected_part]
        try:
            color = get_color_from_str(config.color)
        except ValueError:
            color = (1.0, 1.0, 1.0, 1.0)
        self.set_final_color_from_edit(color)
        self._cross_hair_length = config.size[0]
        self._cross_hair_width = config.size[1]
        self._cross_hair_offset_x = config.offset[0]
        self._cross_hair_offset_y = config.offset[1]
        self._cross_hair_rotate = config.rotate
        self._cross_hair_center_point_visible = config.visible

    def save_easy_mode(self):
        self.setting.easy.color = self._color_text
        self.setting.easy.length = self._cross_hair_length
        self.setting.easy.width = self._cross_hair_width
        self.setting.easy.space = self._cross_hair_space
        self.setting.easy.rotate = self._cross_hair_rotate
        self.setting.easy.center = self._cross_hair_center_point_visible

    def save_current_part(self):
        config = self.setting.advanced[self._selected_part]
        config.color = self._color_text
        config.size[0] = self._cross_hair_length
        config.size[1] = self._cross_hair_width
        config.offset[0] = self._cross_hair_offset_x
        config.offset[1] = self._cross_hair_offset_y
        config.rotate = self._cross_hair_rotate
        config.visible = self._cross_hair_center_point_visible

    @selected_part.setter
    def selected_part(self, value):
        if value != self._selected_part:
            self.save_current_part()
            self._selected_part = value
            self.on_set_selected_part()

    @property
    def cross_hair_center_point_visible(self):
        return self._cross_hair_center_point_visible

    def on_set_cross_hair_center_point_visible(self):
        if self._advanced_mode:
            self.GetBaseUIControl(self.current_selected_path).SetVisible(self._cross_hair_center_point_visible)
        else:
            self.GetBaseUIControl(CROSS_HAIR_CENTER_POINT_PATH).SetVisible(self._cross_hair_center_point_visible)

    @cross_hair_center_point_visible.setter
    def cross_hair_center_point_visible(self, value):
        self._cross_hair_center_point_visible = value
        self.on_set_cross_hair_center_point_visible()

    @property
    def cross_hair_rbg_float(self):
        return self._cross_hair_rbg_float

    @cross_hair_rbg_float.setter
    def cross_hair_rbg_float(self, value):
        self._cross_hair_rbg_float = value
        self.main_color = get_main_color_from_float(self._cross_hair_rbg_float)

    @property
    def cross_hair_rbg_alpha(self):
        return self._cross_hair_rbg_alpha

    @cross_hair_rbg_alpha.setter
    def cross_hair_rbg_alpha(self, value):
        self._cross_hair_rbg_alpha = value
        self.final_color = self.get_final_color_from_picker_and_alpha()

    @property
    def main_color(self):
        return self._main_color

    @main_color.setter
    def main_color(self, value):
        self._main_color = value
        self.picker_color = self.get_picker_color_with_touch_position()

    @property
    def picker_color(self):
        return self._picker_color

    @picker_color.setter
    def picker_color(self, value):
        self._picker_color = value
        self.final_color = (self._picker_color[0], self._picker_color[1], self._picker_color[2], self._cross_hair_rbg_alpha)

    @property
    def final_color(self):
        return self._final_color

    def on_set_final_color(self):
        color = tuple(self._final_color[:3])
        alpha = self._final_color[3]
        if self._advanced_mode:
            self.GetBaseUIControl(self.current_selected_path).asImage().SetSpriteColor(color)
            self.GetBaseUIControl(self.current_selected_path).SetAlpha(alpha)
        else:
            for path in CROSS_HAIR_PART_PATHS:
                control = self.GetBaseUIControl(path)
                control.asImage().SetSpriteColor(color)
                control.SetAlpha(alpha)

    @final_color.setter
    def final_color(self, value):
        self._final_color = value
        self._color_text = self.get_color_text()
        self.on_set_final_color()

    @property
    def color_text(self):
        return self._color_text

    @property
    def touch_position(self):
        return self._touch_position

    @touch_position.setter
    def touch_position(self, value):
        self._touch_position = value
        self.picker_color = self.get_picker_color_with_touch_position()

    def get_color_text(self):
        return "#" + get_rgba_text(*self.final_color)

    def set_picker_offset_delta(self):
        board = self.GetBaseUIControl(DRAG_COLOR_PICKER_BOARD)
        if board:
            size = board.GetSize()
            control = self.GetBaseUIControl(COLOR_PICKER_PATH)
            if control:
                delta = (self._touch_position[0] * (size[0] - 8), self._touch_position[1] * (size[1] - 8))
                control.asInputPanel().SetOffsetDelta(delta)

    def Update(self):
        if self._touch_down_dragging_path is not None:
            button_path = self._touch_down_dragging_path
            control = self.GetBaseUIControl(button_path)
            input_panel_path = button_path[:button_path.rfind("/")]
            size = self.GetBaseUIControl(input_panel_path).GetSize()
            delta = control.asInputPanel().GetOffsetDelta()
            self.touch_position = (delta[0] / (size[0] - 8), delta[1] / (size[1] - 8))
            self.UpdateScreen()

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "cross_hair_mode_toggle")
    def on_cross_hair_mode_toggle_change_binding(self, args):
        self.advanced_mode = args["state"]
        self.UpdateScreen()

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#cross_hair_mode_state")
    def get_cross_hair_mode_state_binding(self):
        return self._advanced_mode

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "cross_hair_part_toggle")
    def on_cross_hair_part_toggle_change_binding(self, args):
        self.selected_part = args["index"]
        self.UpdateScreen()

    @ViewBinder.binding_collection(ViewBinder.BF_BindBool, "cross_hair_part_items", "#part_selected")
    def get_part_selected_binding(self, index):
        return index == self._selected_part

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "cross_hair_part_items", "#cross_hair_part_name")
    def get_cross_hair_part_name_binding(self, index):
        return CROSS_HAIR_PART_NAMES[index]

    @ViewBinder.binding(ViewBinder.BF_SliderChanged | ViewBinder.BF_SliderFinished, "cross_hair_length_change")
    def on_cross_hair_length_change_binding(self, value, isFinish, index):
        self.cross_hair_length = value
        return ViewRequest.Refresh

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#cross_hair_length")
    def get_cross_hair_length_binding(self):
        return self.cross_hair_length

    @ViewBinder.binding(ViewBinder.BF_BindString, "#cross_hair_length_text")
    def get_cross_hair_length_text_binding(self):
        return str(self._cross_hair_length)

    @ViewBinder.binding(ViewBinder.BF_SliderChanged | ViewBinder.BF_SliderFinished, "cross_hair_width_change")
    def on_cross_hair_width_change_binding(self, value, isFinish, index):
        self.cross_hair_width = value
        return ViewRequest.Refresh

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#cross_hair_width")
    def get_cross_hair_width_binding(self):
        return self.cross_hair_width

    @ViewBinder.binding(ViewBinder.BF_BindString, "#cross_hair_width_text")
    def get_cross_hair_width_text_binding(self):
        return str(self._cross_hair_width)

    @ViewBinder.binding(ViewBinder.BF_SliderChanged | ViewBinder.BF_SliderFinished, "cross_hair_offset_x_change")
    def on_cross_hair_offset_x_change_binding(self, value, isFinish, index):
        self.cross_hair_offset_x = value
        return ViewRequest.Refresh

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#cross_hair_offset_x")
    def get_cross_hair_offset_x_binding(self):
        return self.cross_hair_offset_x

    @ViewBinder.binding(ViewBinder.BF_BindString, "#cross_hair_offset_x_text")
    def get_cross_hair_offset_x_text_binding(self):
        return str(self._cross_hair_offset_x)

    @ViewBinder.binding(ViewBinder.BF_SliderChanged | ViewBinder.BF_SliderFinished, "cross_hair_offset_y_change")
    def on_cross_hair_offset_y_change_binding(self, value, isFinish, index):
        self.cross_hair_offset_y = value
        return ViewRequest.Refresh

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#cross_hair_offset_y")
    def get_cross_hair_offset_y_binding(self):
        return self.cross_hair_offset_y

    @ViewBinder.binding(ViewBinder.BF_BindString, "#cross_hair_offset_y_text")
    def get_cross_hair_offset_y_text_binding(self):
        return str(self._cross_hair_offset_y)

    @ViewBinder.binding(ViewBinder.BF_SliderChanged | ViewBinder.BF_SliderFinished, "cross_hair_space_change")
    def on_cross_hair_space_change_binding(self, value, isFinish, index):
        self.cross_hair_space = value
        return ViewRequest.Refresh

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#cross_hair_space")
    def get_cross_hair_space_binding(self):
        return self.cross_hair_space

    @ViewBinder.binding(ViewBinder.BF_BindString, "#cross_hair_space_text")
    def get_cross_hair_space_text_binding(self):
        return str(self._cross_hair_space)

    @ViewBinder.binding(ViewBinder.BF_SliderChanged | ViewBinder.BF_SliderFinished, "cross_hair_rotate_change")
    def on_cross_hair_rotate_change_binding(self, value, isFinish, index):
        self.cross_hair_rotate = value
        return ViewRequest.Refresh

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#cross_hair_rotate")
    def get_cross_hair_rotate_binding(self):
        return self.cross_hair_rotate

    @ViewBinder.binding(ViewBinder.BF_BindString, "#cross_hair_rotate_text")
    def get_cross_hair_rotate_text_binding(self):
        return str(self._cross_hair_rotate)

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "cross_hair_center_point")
    def on_cross_hair_center_point_binding(self, args):
        self.cross_hair_center_point_visible = args["state"]
        self.UpdateScreen()

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#cross_hair_center_point_visible")
    def get_cross_hair_center_point_visible_binding(self):
        return self._cross_hair_center_point_visible

    @ViewBinder.binding(ViewBinder.BF_SliderChanged | ViewBinder.BF_SliderFinished, "cross_hair_rbg_change")
    def on_cross_hair_rbg_change_binding(self, value, isFinish, index):
        self.cross_hair_rbg_float = value
        return ViewRequest.Refresh

    @ViewBinder.binding(ViewBinder.BF_SliderChanged | ViewBinder.BF_SliderFinished, "cross_hair_alpha_change")
    def on_cross_hair_alpha_change_binding(self, value, isFinish, index):
        self.cross_hair_rbg_alpha = value
        return ViewRequest.Refresh

    def get_picker_color_with_touch_position(self):
        (r, g, b, _) = self._main_color
        sr = (1 - (self._touch_position[0] * (1 - r))) * (1 - self._touch_position[1])
        sg = (1 - (self._touch_position[0] * (1 - g))) * (1 - self._touch_position[1])
        sb = (1 - (self._touch_position[0] * (1 - b))) * (1 - self._touch_position[1])
        return (sr, sg, sb, 1.0)

    def get_final_color_from_picker_and_alpha(self):
        return (self._picker_color[0], self._picker_color[1], self._picker_color[2], self._cross_hair_rbg_alpha)

    @ViewBinder.binding(ViewBinder.BF_ButtonClick, "cross_hair_adjuster.color_picker_base")
    def on_color_picker_base_binding(self, args):
        button_path = args["ButtonPath"][SCREEN_SLICE:]
        control = self.GetBaseUIControl(button_path)
        TouchPosX = args["TouchPosX"]
        TouchPosY = args["TouchPosY"]
        size = control.GetSize()
        pos = control.GetGlobalPosition()
        self.touch_position = ((TouchPosX - pos[0]) / size[0], (TouchPosY - pos[1]) / size[1])
        self.set_picker_offset_delta()
        self.UpdateScreen()

    @ViewBinder.binding(ViewBinder.BF_ButtonClick, "cross_hair_adjuster.color_picker")
    def click_color_picker_binding(self, args):
        button_path = args["ButtonPath"][SCREEN_SLICE:]
        control = self.GetBaseUIControl(button_path)
        ButtonState = args["ButtonState"]
        if ButtonState:
            self._touch_down_dragging_path = button_path
        else:
            self._touch_down_dragging_path = None
        input_panel_path = button_path[:button_path.rfind("/")]
        size = self.GetBaseUIControl(input_panel_path).GetSize()
        delta = control.asInputPanel().GetOffsetDelta()
        self.touch_position = (delta[0] / (size[0] - 8), delta[1] / (size[1] - 8))
        self.UpdateScreen()

    @ViewBinder.binding(ViewBinder.BF_BindFloat, "#cross_hair_rbg_float")
    def get_cross_hair_rbg_float_binding(self):
        return self._cross_hair_rbg_float

    @ViewBinder.binding(ViewBinder.BF_BindColor, "#slider_box_color")
    def get_slider_box_color_binding(self):
        return self._main_color

    @ViewBinder.binding(ViewBinder.BF_BindColor, "#picker_color")
    def get_picker_color_binding(self):
        return self._picker_color

    @ViewBinder.binding(ViewBinder.BF_BindColor, "#final_color")
    def get_final_color_binding(self):
        return self._final_color

    @ViewBinder.binding(ViewBinder.BF_BindFloat, "#final_alpha")
    def get_final_alpha_binding(self):
        return self._cross_hair_rbg_alpha

    def set_final_color_from_edit(self, color):
        self._final_color = color
        self._color_text = self.get_color_text()
        self._cross_hair_rbg_alpha = color[3]
        self._picker_color = (color[0], color[1], color[2], 1.0)
        min_channel = min(color[:3])
        max_channel = max(color[:3])
        if min_channel == max_channel:
            self._touch_position = (0, 1 - min_channel)
            self.set_picker_offset_delta()
            return
        factor = 1.0 / (max_channel - min_channel)
        self._main_color = ((color[0] - min_channel) * factor, (color[1] - min_channel) * factor, (color[2] - min_channel) * factor, 1.0)
        self._cross_hair_rbg_float = get_float_from_main_color(*self._main_color)
        x = math.sqrt(max_channel - min_channel)
        self._touch_position = (x, 1 - x)
        self.set_picker_offset_delta()

    @ViewBinder.binding(ViewBinder.BF_EditChanged | ViewBinder.BF_EditFinished, "cross_hair_adjuster.color_rgba_text")
    def on_edit_color_rgba_text_binding(self, args):
        text = args["Text"]
        finish = args["Finish"]
        if finish:
            text = text.upper()
            if text.upper() == self._color_text:
                return ViewRequest.Nothing
            try:
                color = get_color_from_str(text)
            except ValueError:
                return ViewRequest.Nothing
            self.set_final_color_from_edit(color)
            return ViewRequest.Refresh
        return ViewRequest.Nothing

    @ViewBinder.binding(ViewBinder.BF_BindString, "#color_rgba_text")
    def get_color_rgba_text_binding(self):
        return self._color_text
