# -*- coding: utf-8 -*-

from .BaseClientSystem import BaseClientSystem

class HudAddonClient(BaseClientSystem):
    def __init__(self, namespace, name):
        super(HudAddonClient, self).__init__(namespace, name)
        self._modules = []
        self.Setup()

    def Update(self):
        for m in self._modules:
            m.Update()

    def Destroy(self):
        for m in self._modules:
            m.Destroy()

    def register(self, module):
        m = module(self)
        print "register client module:",
        print module.__name__
        setattr(self, module.__name__, m)
        self._modules.append(m)

    def Setup(self):
        from .module.LobbyHudModule import LobbyHudModule

        self.register(LobbyHudModule)
        from .module.BedwarShopModule import BedwarShopModule

        self.register(BedwarShopModule)
        from .module.HexSelectionModule import HexSelectionModule

        self.register(HexSelectionModule)
        from .module.GameHudModule import GameHudModule

        self.register(GameHudModule)
        from .module.KitBattleModule import KitBattleModule

        self.register(KitBattleModule)
        from .module.RegionShow import RegionShow

        self.register(RegionShow)
        from .module.HornClientModule import HornClientModule

        self.register(HornClientModule)
        from .module.MeetConditionRewardModule import MeetConditionRewardModule

        self.register(MeetConditionRewardModule)
        from .module.GameSettingsModule import GameSettingsModule

        self.register(GameSettingsModule)
        from .module.SigninGiftModule import SigninGiftModule

        self.register(SigninGiftModule)
        from .module.QuiverHudModule import QuiverHudModule

        self.register(QuiverHudModule)
        from .module.TarkovMarketModule import TarkovMarketModule

        self.register(TarkovMarketModule)
        from .module.ReportTrackHudClientModule import ReportTrackHudClientModule

        self.register(ReportTrackHudClientModule)
        from .module.FurnitureModule import FurnitureModule

        self.register(FurnitureModule)
        from .module.FasterNetGameClientModule import FasterNetGameClientModule

        self.register(FasterNetGameClientModule)
        from .module.NeteaseStoreClientModule import NeteaseStoreClientModule

        self.register(NeteaseStoreClientModule)
        from .module.PocketModerClientModule import PocketModerClientModule

        self.register(PocketModerClientModule)
        from .module.ClipboardClientModule import ClipboardClientModule

        self.register(ClipboardClientModule)
        from .module.SoundScrollInfoCientModule import SoundScrollInfoCientModule

        self.register(SoundScrollInfoCientModule)
        from .module.SkyRenderClientModule import SkyRenderClientModule

        self.register(SkyRenderClientModule)
