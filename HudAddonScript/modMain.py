# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from mod.common.mod import Mod
from .config.modConfig import *

@Mod.Binding(name=ModName, version=ModVersion)
class HudAddonMod(object):
    def __init__(self):
        pass

    @Mod.InitClient()
    def client_init(self):
        clientApi.RegisterSystem(ModName, ClientSystemName, ClientSystemClsPath)

    @Mod.DestroyClient()
    def destroy_client(self):
        pass
