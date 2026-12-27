# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from .common import CompFactory

clientCompFactory = clientApi.GetEngineCompFactory()
EngineCompFactoryClient = clientCompFactory.__class__
class ClientCompFactory(CompFactory):
    def __init__(self, instance):
        super(ClientCompFactory, self).__init__(instance)

    def auto_binding(self, system=None):
        if system is None:
            from ..config.modConfig import ModName, ClientSystemName

            system = clientApi.GetSystem(ModName, ClientSystemName)
        if system:
            engineName = clientApi.GetEngineNamespace()
            engineSystem = clientApi.GetEngineSystemName()
            system.ListenForEvent(engineName, engineSystem, "RemoveEntityClientEvent", self, self._on_remove_entity_binding, priority=0)


compFactory = ClientCompFactory(clientCompFactory)
