# -*- coding: utf-8 -*-

import weakref
import mod.client.extraClientApi as clientApi
from ...config.modConfig import *
from ...util.listen import Listen

engineName = clientApi.GetEngineNamespace()
engineSystem = clientApi.GetEngineSystemName()
class BaseClientModule(object):
    ListenDict = {
    Listen.minecraft: (engineName, engineSystem),
    Listen.client: (ModName, ClientSystemName),
    Listen.server: (ModName, ServerSystemName)
    }
    def __init__(self, system):
        if isinstance(system, weakref.ProxyTypes):
            self.system = system
        else:
            self.system = weakref.proxy(system)
        self.levelId = clientApi.GetLevelId()
        self.playerId = clientApi.GetLocalPlayerId()
        self.__auto_listen__()

    def __auto_listen__(self):
        for key in dir(self):
            if key.startswith("__"):
                continue
            obj = getattr(self, key, None)
            if callable(obj) and hasattr(obj, "listen_event"):
                event = getattr(obj, "listen_event")
                _type = getattr(obj, "listen_type")
                priority = getattr(obj, "listen_priority")
                self.listen(event, obj, _type=_type, priority=priority)

    def listen_to_pocket_mod(self, event, func):
        self.ListenForEvent("PocketModerMod", "PocketModerClientSystem", event, self, func)

    def listen(self, event, func, _type=Listen.minecraft, priority=0):
        if _type not in self.ListenDict:
            return
        (name, system) = self.ListenDict[_type]
        event_name = event if isinstance(event, str) else event.__name__
        self.system.ListenForEvent(name, system, event_name, self, func, priority=priority)

    def unlisten(self, event, func, _type=Listen.minecraft, priority=0):
        if _type not in self.ListenDict:
            return
        (name, system) = self.ListenDict[_type]
        event_name = event if isinstance(event, str) else event.__name__
        self.system.UnListenForEvent(name, system, event_name, self, func, priority=priority)

    def ListenForEvent(self, namespace, systemName, eventName, instance, func, priority=0):
        return self.system.ListenForEvent(namespace, systemName, eventName, instance, func, priority=priority)

    def UnListenForEvent(self, namespace, systemName, eventName, instance, func, priority=0):
        return self.system.UnListenForEvent(namespace, systemName, eventName, instance, func, priority=priority)

    def Update(self):
        pass

    def Destroy(self):
        pass

    def NotifyToServer(self, eventName, eventData):
        return self.system.NotifyToServer(eventName, eventData)

    def BroadcastEvent(self, eventName, eventData):
        self.system.BroadcastEvent(eventName, eventData)

    def CreateEngineSfx(self, path, pos=None, rot=None, scale=None):
        return self.system.CreateEngineSfx(path, pos=pos, rot=rot, scale=scale)

    def CreateEngineSfxFromEditor(self, path, pos=None, rot=None, scale=None):
        return self.system.CreateEngineSfxFromEditor(path, pos=pos, rot=rot, scale=scale)

    def CreateEngineParticle(self, path, pos):
        return self.system.CreateEngineParticle(path, pos)

    def CreateEngineEffectBind(self, path, bindEntity, aniName):
        return self.system.CreateEngineEffectBind(path, bindEntity, aniName)

    def DestroyEntity(self, entityId):
        return self.system.DestroyEntity(entityId)
