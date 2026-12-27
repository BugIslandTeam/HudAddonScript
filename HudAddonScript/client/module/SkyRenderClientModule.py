# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from .BaseClientModule import BaseClientModule

compFactory = clientApi.GetEngineCompFactory()
engineName = clientApi.GetEngineNamespace()
engineSystem = clientApi.GetEngineSystemName()
textureList = [
    "textures/environment/overworld_cubemap/cubemap_0",
    "textures/environment/overworld_cubemap/cubemap_1",
    "textures/environment/overworld_cubemap/cubemap_2",
    "textures/environment/overworld_cubemap/cubemap_3",
    "textures/environment/overworld_cubemap/cubemap_4",
    "textures/environment/overworld_cubemap/cubemap_5"
    ]
class SkyRenderClientModule(BaseClientModule):
    def __init__(self, system):
        super(SkyRenderClientModule, self).__init__(system)
        self.onRegister()

    def onRegister(self):
        self.listen("DimensionChangeFinishClientEvent", self.OnDimensionChange)

    def OnDimensionChange(self, args):
        if args["toDimensionId"] == 3:
            comp = clientApi.GetEngineCompFactory().CreateSkyRender(clientApi.GetLevelId())
            comp.SetSkyTextures(textureList)
