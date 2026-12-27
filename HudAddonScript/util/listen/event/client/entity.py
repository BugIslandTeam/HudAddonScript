# -*- coding: utf-8 -*-

from ..base_event import BaseEvent

class ApproachEntityClientEvent(BaseEvent):
    """
    玩家靠近生物时触发
    """
    playerId = None
    entityId = None


class EntityModelChangedClientEvent(BaseEvent):
    """
    触发时机：实体模型切换时触发
    """
    entityId = None
    newModel = None
    oldModel = None


class EntityStopRidingEvent(BaseEvent):
    """触发时机：当实体停止骑乘时
    以下情况不允许取消
        - ride组件StopEntityRiding接口
        - 玩家传送时
        - 坐骑死亡时
        - 玩家睡觉时
        - 玩家死亡时
        - 未驯服的马
        - 怕水的生物坐骑进入水里
        - 切换维度
    """
    id = None
    rideId = None
    exitFromRider = None
    entityIsBeingDestroyed = None
    switchingRides = None
    cancel = None


class HealthChangeClientEvent(BaseEvent):
    """
    生物生命值发生变化时触发
    """
    entityId = None
    _from = None
    to = None
    def __getattribute__(self, name):
        if name == "_from":
            return self.__dict__["from"]
        return super(HealthChangeClientEvent, self).__getattribute__(name)

    def __setattr__(self, name, value):
        if name == "_from":
            self.__dict__["from"] = value
        else:
            super(HealthChangeClientEvent, self).__setattr__(name, value)


class LeaveEntityClientEvent(BaseEvent):
    """玩家远离生物时触发"""
    playerId = None
    entityId = None


class OnGroundClientEvent(BaseEvent):
    """
    实体着地事件。玩家，沙子，铁砧，掉落的物品，点燃的TNT掉落地面时触发，其余实体着地不触发。

    - id : str 实体id

    """


class StartRidingClientEvent(BaseEvent):
    """
    触发时机：一个实体即将骑乘另外一个实体
    """
    cancel = None
    actorId = None
    victimId = None
