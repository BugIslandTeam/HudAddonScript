# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from .BaseScreenNode import BaseScreenNode
from ...config.modConfig import ModName, ClientSystemName

class BaseHudNode(BaseScreenNode):
    def __init__(self, namespace, name, param):
        super(BaseHudNode, self).__init__(namespace, name, param)
        self._client_system = None
        self._button_touching_down = set()
        self._button_path_binding = {}

    def HideUI(self):
        self.SetScreenVisible(False)

    def ShowUI(self):
        self.SetScreenVisible(True)

    def add_button_bind(self, path, func, *args, **kwargs):
        self._button_path_binding[path] = (func, args, kwargs)

    def remove_button_bind(self, path):
        if path in self._button_path_binding:
            self._button_path_binding.pop(path)

    def call_button_bind(self, path):
        if path in self._button_path_binding:
            (func, args, kwargs) = self._button_path_binding[path]
            try:
                func(*args, **kwargs)
            except Exception, e:
                print e

    def add_button_bind_with(self, path, func, *args, **kwargs):
        self.add_button_event_handler(path, touch_down=self.on_button_touch, touch_up=self.on_button_touch, touch_cancel=self.on_button_touch_cancel)
        self.add_button_bind(path, func, *args, **kwargs)

    def on_button_touch_cancel(self, args):
        ButtonPath = args["ButtonPath"]
        if ButtonPath in self._button_touching_down:
            self._button_touching_down.remove(ButtonPath)

    def on_button_touch(self, args):
        ButtonState = args["ButtonState"]
        ButtonPath = args["ButtonPath"]
        if ButtonState:
            self._button_touching_down.clear()
            self._button_touching_down.add(ButtonPath)
        else:
            if ButtonPath in self._button_touching_down:
                self._button_touching_down.clear()
                self.call_button_bind(ButtonPath)
                return True
            self._button_touching_down.clear()
        return False

    @property
    def client_system(self):
        if self._client_system is None:
            self._client_system = clientApi.GetSystem(ModName, ClientSystemName)
        return self._client_system

    def add_button_event_handler(self, path, touch_down=None, touch_up=None, touch_cancel=None, **kwargs):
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
