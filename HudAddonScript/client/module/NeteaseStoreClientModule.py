# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from .BaseClientModule import BaseClientModule

class NeteaseStoreClientModule(BaseClientModule):
    def __init__(self, system):
        super(NeteaseStoreClientModule, self).__init__(system)
        self.onRegister()

    def onRegister(self):
        self.ListenForEvent("HeyStore", "HeyStoreClientSystem", "OpenNeteaseStoreEvent", self, self.OpenNeteaseStore)

    def OpenNeteaseStore(self, args):
        levelId = clientApi.GetLevelId()
        comp = clientApi.GetEngineCompFactory().CreateNeteaseShop(levelId)
        if len(args) == 0 or ("categoryName" in args and args["categoryName"] == "" and "itemName" in args and args["itemName"] == ""):
            comp.OpenShopWindow()
        else:
            categoryName = args["categoryName"]
            itemName = args["itemName"]
            comp.OpenItemDetailWindow(categoryName, itemName)
