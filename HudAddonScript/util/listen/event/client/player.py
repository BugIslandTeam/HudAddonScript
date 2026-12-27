# -*- coding: utf-8 -*-

from ..base_event import BaseEvent

class ApproachEntityClientEvent(BaseEvent):
    """玩家靠近生物时触发"""
    playerId = None
    entityId = None


class LeaveEntityClientEvent(BaseEvent):
    """玩家远离生物时触发"""
    playerId = None
    entityId = None


class DimensionChangeClientEvent(BaseEvent):
    """玩家维度改变时客户端抛出

    当通过传送门从末地回到主世界时，toY值为32767，其他情况一般会比设置值高1.62
    """
    playerId = None
    fromDimensionId = None
    toDimensionId = None
    fromX = None
    fromY = None
    fromZ = None
    toX = None
    toY = None
    toZ = None


class DimensionChangeFinishClientEvent(BaseEvent):
    """玩家维度改变完成后客户端抛出
    当通过传送门从末地回到主世界时，toPos的y值为32767，其他情况一般会比设置值高1.62
    """
    playerId = None
    fromDimensionId = None
    toDimensionId = None
    toPos = None


class ExtinguishFireClientEvent(BaseEvent):
    """
    玩家扑灭火焰时触发。下雨，倒水等方式熄灭火焰不会触发。
    """
    pos = None
    playerId = None
    cancel = None


class GameTypeChangedClientEvent(BaseEvent):
    """个人游戏模式发生变化时客户端触发。
    游戏模式：GetMinecraftEnum().GameType.*:Survival，Creative，Adventure分别为0~2 默认游戏模式发生变化时最后反映在个人游戏模式之上。
    """
    playerId = None
    oldGameType = None
    newGameType = None


class OnPlayerHitBlockClientEvent(BaseEvent):
    """
    触发时机：通过OpenPlayerHitBlockDetection打开方块碰撞检测后，当玩家碰撞到方块时触发该事件。玩家着地时会触发OnGroundClientEvent，而不是该事件。客户端和服务端分别作碰撞检测，可能两个事件返回的结果略有差异。
    """
    playerId = None
    posX = None
    posY = None
    posZ = None
    blockId = None
    auxValue = None


class OnPlayerHitMobClientEvent(BaseEvent):
    """
    触发时机：通过OpenPlayerHitMobDetection打开生物碰撞检测后，当有生物与玩家碰撞时触发该事件。注：客户端和服务端分别作碰撞检测，可能两个事件返回的结果略有差异。
    """
    playerList = None


class PerspChangeClientEvent(BaseEvent):
    """视角切换时会触发的事件
    视角数字代表含义 0: 第一人称 1: 第三人称背面 2: 第三人称正面
    """
    _from = None
    to = None
    def __getattribute__(self, name):
        if name == "_from":
            return self.__dict__["from"]
        return super(PerspChangeClientEvent, self).__getattribute__(name)

    def __setattr__(self, name, value):
        if name == "_from":
            self.__dict__["from"] = value
        else:
            super(PerspChangeClientEvent, self).__setattr__(name, value)
