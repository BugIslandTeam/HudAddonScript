# -*- coding: utf-8 -*-

import weakref
import mod.client.extraClientApi as clientApi
from HudAddonScript.client.manager.bedwar import BedwarShopManager
from HudAddonScript.util.common import catch
from .BaseScreenNode import BaseScreenNode, BASEPATH, ViewBinder

compFactory = clientApi.GetEngineCompFactory()
gameComp = compFactory.CreateGame(clientApi.GetLevelId())
CURRENCY_GRID_PATH = BASEPATH + "/root/screen_panel/content_panel/shop_content_panel/top_title/currency_grid"
EXP_CURRENCY_GRID_PATH = BASEPATH + "/root/screen_panel/content_panel/shop_content_panel/top_title/exp_currency_grid"

class BedwarShop(BaseScreenNode):
    ui_key = "bedwar_shop"
    def __init__(self, namespace, name, param):
        super(BedwarShop, self).__init__(namespace, name, param)
        if param and isinstance(param, dict) and "module" in param:
            self.module = weakref.proxy(param["module"])
        else:
            self.module = None
        self.notify_control = None
        self.current_shop_index = 0
        self.shop_mgr = BedwarShopManager()
        self.notify_path = BASEPATH + "/root/screen_panel/content_panel/shop_content_panel/notify_panel/notify"
        self.notify_fade_timer = None

    def InitModule(self, module):
        self.module = weakref.proxy(module)

    @catch
    def Create(self):
        self.notify_control = self.GetBaseUIControl(self.notify_path).asLabel()
        self.GetBaseUIControl(CURRENCY_GRID_PATH).SetVisible(not self.shop_mgr.exp_mode)
        self.GetBaseUIControl(EXP_CURRENCY_GRID_PATH).SetVisible(self.shop_mgr.exp_mode)

    def Destroy(self):
        if self.notify_fade_timer:
            gameComp.CancelTimer(self.notify_fade_timer)

    def ShowNotify(self, text):
        if self.notify_control:
            self.notify_control.SetText(text)
            self.AddNotifyFadeTimer()

    def AddNotifyFadeTimer(self):
        if self.notify_fade_timer:
            gameComp.CancelTimer(self.notify_fade_timer)
        self.notify_fade_timer = gameComp.AddTimer(3, self.ShowNotify, "")

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "bedwar_shop.buy_item")
    def BuyItem(self, args):
        index = args["#collection_index"]
        if self.module:
            self.module.PlayerWantToBuy(self.current_shop_index, index)

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "bedwar_shop.close")
    def CilckClose(self, args):
        clientApi.PopScreen()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "bedwar_shop.use_server_form")
    def ClickUseOld(self, args):
        if self.module:
            self.module.PlayerWantUseOld()
        clientApi.PopScreen()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "bedwar_shop.change_item_prev")
    def ClickChangePrev(self, args):
        if self.module:
            self.module.PlayerWantEditPrev()
        clientApi.PopScreen()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "bedwar_shop.left_panel_tab_increment")
    def left_panel_tab_increment(self, args):
        self.current_shop_index += 1
        if self.current_shop_index >= 7:
            self.current_shop_index = 0
        self.shop_mgr.selected_index = self.current_shop_index

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "bedwar_shop.left_panel_tab_decrement")
    def left_panel_tab_decrement(self, args):
        self.current_shop_index -= 1
        if self.current_shop_index < 0:
            self.current_shop_index = 6
        self.shop_mgr.selected_index = self.current_shop_index

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "left_navigation_tab")
    def OnToggleChange(self, args):
        """
        选择某个分页
        """
        index = args["index"]
        state = args["state"]
        if state and index != self.current_shop_index:
            self.current_shop_index = index
            self.shop_mgr.selected_index = self.current_shop_index

    @ViewBinder.binding_collection(ViewBinder.BF_BindBool, "navigation_items", "#toggle_state")
    def toggle_state(self, index):
        return index == self.current_shop_index

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "navigation_items", "#shop_label")
    def GetShopLabel(self, index):
        return self.shop_mgr.get_shop_label(index)

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#shop_total_items")
    def OnGetShopLen(self):
        return self.shop_mgr.shop_len

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "player_currency", "#currency_num")
    def GetPlayerCurrencyNum(self, index):
        if index == 0:
            if self.shop_mgr.exp_mode:
                return self.shop_mgr.exp_num
            return self.shop_mgr.iron_num
        if index == 1:
            return self.shop_mgr.gold_num
        if index == 2:
            return self.shop_mgr.diamond_num
        if index == 3:
            return self.shop_mgr.emerald_num
        return "0"

    @ViewBinder.binding_collection(ViewBinder.BF_BindBool, "shop_items_collection", "#item_can_buy_texture_binding")
    def GetItemCanBuy(self, index):
        return self.shop_mgr.get_can_buy(index)

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "shop_items_collection", "#item_lore_binding")
    def GetItemLore(self, index):
        return self.shop_mgr.get_goods_lore(index)

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "shop_items_collection", "#item_need_num_binding")
    def GetItemNeedNum(self, index):
        return self.shop_mgr.get_item_need_num(index)

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "shop_items_collection", "#item_need_texture_binding")
    def GetItemNeedTexture(self, index):
        return self.shop_mgr.get_item_need_type(index)

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "shop_items_collection", "#item_reward_num_binding")
    def GetItemRewardNum(self, index):
        return self.shop_mgr.get_item_reward_num(index)

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "shop_items_collection", "#item_reward_name_binding")
    def GetItemRewardName(self, index):
        return self.shop_mgr.get_item_reward_name(index)

    @ViewBinder.binding_collection(ViewBinder.BF_BindInt, "shop_items_collection", "#item_id_aux")
    def GetItemItemAuxId(self, index):
        return self.shop_mgr.get_item_reward_id_aux(index)

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "shop_items_collection", "#focus_identifier")
    def focus_identifier(self, index):
        return "item_{}".format(index)

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "shop_items_collection", "#focus_change_down")
    def focus_change_down(self, index):
        next_index = index + 1
        if next_index == self.shop_mgr.shop_len:
            return "item_0"
        return "item_{}".format(next_index)

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "shop_items_collection", "#focus_change_up")
    def focus_change_up(self, index):
        if index == 0:
            return "item_{}".format(self.shop_mgr.shop_len - 1)
        return "item_{}".format(index - 1)

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "shop_items_collection", "#focus_change_left")
    def focus_change_left(self, index):
        return "tab_{}".format(self.shop_mgr.selected_index)
