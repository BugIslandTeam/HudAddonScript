# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from HudAddonScript.util.mixin.ui_binding import UiBindingMixin
from HudAddonScript.util.mixin.cls_path import ClassPathMixin

ScreenProxy = clientApi.GetUIScreenProxyCls()
ScreenNode = clientApi.GetScreenNodeCls()
NativeScreenManager = clientApi.GetNativeScreenManagerCls()
manager = NativeScreenManager.instance()
class FakeScreenNode(ScreenNode):
    def SetBindBool(self, path, name, value):
        pass

    def SetBindInt(self, path, name, value):
        pass

    def SetBindFloat(self, path, name, value):
        pass

    def SetBindString(self, path, name, value):
        pass


class BaseScreenProxy(ClassPathMixin, UiBindingMixin, ScreenProxy):
    screenNode = None
    def __init__(self, screenName, screenNode):
        super(BaseScreenProxy, self).__init__(screenName, screenNode)

    def OnCreate(self):
        pass

    def OnDestroy(self):
        pass

    @classmethod
    def register(cls, screen_name):
        manager.RegisterScreenProxy(screen_name, cls.cls_path())

    @classmethod
    def unregister(cls, screen_name):
        manager.UnRegisterScreenProxy(screen_name, cls.cls_path())
