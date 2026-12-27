# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from ...config.modConfig import ModName
from ...util.mixin.cls_path import ClassPathMixin
from ...util.mixin.ui_binding import UiBindingMixin

ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
ScreenNode = clientApi.GetScreenNodeCls()
compFactory = clientApi.GetEngineCompFactory()
BASEPATH = "/variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel"

class BaseScreenNode(ClassPathMixin, UiBindingMixin, ScreenNode):
    ui_key = None
    def __init__(self, namespace, name, param):
        ScreenNode.__init__(self, namespace, name, param)

    @classmethod
    def get_ui_key(cls):
        if isinstance(cls.ui_key, str):
            return cls.ui_key
        return cls.__name__

    @classmethod
    def register(cls, screen_def):
        return clientApi.RegisterUI(ModName, cls.get_ui_key(), cls.cls_path(), screen_def)

    @classmethod
    def create_screen(cls, **kwargs):
        return clientApi.CreateUI(ModName, cls.get_ui_key(), kwargs)

    @classmethod
    def push_screen(cls, **kwargs):
        return clientApi.PushScreen(ModName, cls.get_ui_key(), kwargs)

    @classmethod
    def get_instance(cls):
        return clientApi.GetUI(ModName, cls.get_ui_key())

    @classmethod
    def pop_screen(cls):
        """这个关闭的只是最上层UI，不一定是自己"""
        return clientApi.PopScreen()

    @classmethod
    def remove_screen(cls):
        instance = clientApi.GetUI(ModName, cls.get_ui_key())
        if instance:
            instance.SetRemove()

    def popup_text(self, *messages):
        if not messages:
            return
        base_control = self.GetBaseUIControl(BASEPATH)
        if base_control:
            popup_control = base_control.GetChildByName("selected_item_details")
            if popup_control:
                popup_control.resetAnimation()
            else:
                popup_control = self.CreateChildControl("common.selected_item_details", "selected_item_details", base_control, True)
            if popup_control:
                label_control = popup_control.GetChildByPath("/item_panel_image/item_text_label")
                label_control.asLabel().SetText("\n".join(messages))
