# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from HudAddonScript.client.manager.furniture import FurnitureManager
from HudAddonScript.client.manager.utils import GetItemIdAux
from HudAddonScript.util.common import catch

compFactory = clientApi.GetEngineCompFactory()
gameComp = compFactory.CreateGame(clientApi.GetLevelId())
ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
ScreenNode = clientApi.GetScreenNodeCls()
BASEPATH = "/variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel"
RIGHT_SCROLL_PANEL_PATH = BASEPATH + "/content/right_content_panel/contents/scroll_panel"
EXCHANGE_PRICES_PANEL_PATH = BASEPATH + "/content/right_content_panel/contents/exchange_prices_panel"
PRICE_INFO_LABEL_PATH = BASEPATH + "/content/right_content_panel/contents/exchange_prices_panel/price_info"
LEFT_SCROLL_PANEL_PATH = BASEPATH + "/content/navigation_bar_panel/scroll_panel"
LEFT_CHANGING_PANEL_PATH = BASEPATH + "/content/navigation_bar_panel/changing_panel"

class furniture_change_menu(ScreenNode):
    furniture_manager = FurnitureManager()
    @catch
    def __init__(self, namespace, name, param):
        super(furniture_change_menu, self).__init__(namespace, name, param)
        self.module = None
        self.toggle_index = 0
        self.convertible_items = []
        self.prices = {}
        self.price_list = []
        self.isConverting = False
        self.current_price_type = None
        self._need_update = False
        self._selected_item = None
        self._origin_item = None
        if param and isinstance(param, dict):
            self.module = param.get("module")

    def Create(self):
        self.furniture_manager.refresh_inventory()
        self.InitConvertibleItems()

    def UpdateNode(self):
        self._need_update = True

    def Update(self):
        if self._need_update:
            self._need_update = False
            self.UpdateScreen()

    def popup_text(self, *messages):
        if not messages:
            return
        base_control = self.GetBaseUIControl(BASEPATH)
        if base_control:
            popup_control = base_control.GetChildByName("selected_item_details")
            if popup_control:
                popup_control.resetAnimation()
            else:
                popup_control = self.CreateChildControl("common.selected_item_details", "selected_item_details", base_control, True)
            if popup_control:
                label_control = popup_control.GetChildByPath("/item_panel_image/item_text_label")
                label_control.asLabel().SetText("\n".join(messages))

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "left_navigation_toggle")
    def on_left_navigation_toggle_change(self, args):
        index = args["index"]
        state = args["state"]
        if state:
            self.toggle_index = index
            self.InitConvertibleItems()
            self.ChangeExchangePricesPanelVisible(False)
            self._selected_item = None
            self.UpdateNode()

    def GoBack(self):
        self.isConverting = False
        self.InitConvertibleItems()
        self.ChangeConvertPanelVisible(False)
        self.ChangeExchangePricesPanelVisible(False)
        self._selected_item = None
        self.UpdateNode()

    def InitConvertibleItems(self):
        group = self.furniture_manager.group_list[self.toggle_index]
        self.convertible_items = self.furniture_manager.group_items[group]

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#furniture_total_size")
    def get_furniture_total_size(self):
        return len(self.convertible_items)

    @ViewBinder.binding_collection(ViewBinder.BF_BindInt, "furniture_collection", "#item_id_aux")
    def get_furniture_item_id_aux(self, index):
        itemName = self.convertible_items[index]
        return GetItemIdAux(itemName)

    @ViewBinder.binding_collection(ViewBinder.BF_BindBool, "furniture_collection", "#is_selected")
    def get_furniture_item_is_selected(self, index):
        if index >= len(self.convertible_items):
            return False
        itemName = self.convertible_items[index]
        if itemName == self._selected_item:
            return True
        return False

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "furniture_collection", "#furniture_name")
    def get_furniture_name(self, index):
        itemName = self.convertible_items[index]
        return self.furniture_manager.furniture_configs[itemName].get("display_name", itemName)

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.close_node")
    def cilck_close(self, args):
        if self.isConverting:
            self.GoBack()
        else:
            self.SetRemove()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "furniture_change_menu.change_or_buy")
    def cilck_change_or_buy(self, args):
        index = args["#collection_index"]
        priceType = self.price_list[index]
        if self.module and self._selected_item in self.furniture_manager.furniture_configs and self.current_price_type in self.furniture_manager.furniture_configs[self._selected_item] and priceType in self.furniture_manager.furniture_configs[self._selected_item][self.current_price_type]:
            if self.current_price_type == "convertPrice" and self._origin_item is not None:
                self.module.ConvertFurniture(self._origin_item, self._selected_item, self.furniture_manager.getSlot(self._origin_item), priceType)
            elif self.current_price_type == "buyPrice":
                self.module.BuyFurniture(self._selected_item, priceType)
        if self.isConverting and self.furniture_manager.player_convertible_items[self._origin_item] <= 1:
            self.GoBack()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "furniture_change_menu.furniture_item")
    def cilck_furniture_item(self, args):
        index = args["#collection_index"]
        group = self.furniture_manager.group_list[self.toggle_index]
        if self.toggle_index == 0:
            if not self.isConverting:
                selected = self.furniture_manager.group_items[group][index]
                self._selected_item = None
                self._origin_item = selected
                self.convertible_items = self.furniture_manager.get_converts_by_item_name(selected)
                if self.convertible_items:
                    self.ChangeConvertPanelVisible(True)
                    self.SetOriginItem(selected)
                    self.SetTargetItem(False)
                    self.isConverting = True
                else:
                    self.ChangeConvertPanelVisible(False)
            else:
                selected = self.convertible_items[index]
                self._selected_item = selected
                self.SetTargetItem(selected)
                self.GetPrices(selected, priceType="convertPrice")
        else:
            self.isConverting = False
            self.convertible_items = self.furniture_manager.group_items[group]
            selected = self.furniture_manager.group_items[group][index]
            self._selected_item = selected
            self.GetPrices(selected, priceType="buyPrice")
        self.UpdateNode()

    def GetPrices(self, selected, priceType="buyPrice"):
        self.current_price_type = priceType
        item = self.furniture_manager.furniture_configs[selected]
        if priceType in item:
            self.prices = item[priceType]
            self.price_list = sorted(self.prices.keys(), reverse=True)
        else:
            self.prices = {}
            del self.price_list[:]
        if self.price_list:
            self.ChangeExchangePricesPanelVisible(True)
        else:
            self.ChangeExchangePricesPanelVisible(False)

    def SetOriginItem(self, itemName, itemAux=0):
        control = self.GetBaseUIControl(LEFT_CHANGING_PANEL_PATH + "/origin_item_panel/item_renderer")
        if control:
            self.SetItemRenderer(control, itemName, itemAux)

    def SetTargetItem(self, itemName, itemAux=0):
        control = self.GetBaseUIControl(LEFT_CHANGING_PANEL_PATH + "/target_item_panel/item_renderer")
        if control:
            self.SetItemRenderer(control, itemName, itemAux)

    @staticmethod
    def SetItemRenderer(control, itemName, itemAux=0):
        if isinstance(itemName, str):
            control.SetVisible(True)
            item_renderer = control.asItemRenderer()
            if item_renderer:
                item_renderer.SetUiItem(itemName, itemAux)
        else:
            control.SetVisible(False)

    def ChangeExchangePricesPanelVisible(self, visible, forceUpdate=False):
        control = self.GetBaseUIControl(EXCHANGE_PRICES_PANEL_PATH)
        control.SetVisible(visible, forceUpdate=forceUpdate)

    def ChangeConvertPanelVisible(self, visible, forceUpdate=False):
        control = self.GetBaseUIControl(LEFT_SCROLL_PANEL_PATH)
        if control:
            control.SetVisible(not visible, forceUpdate=forceUpdate)
        control = self.GetBaseUIControl(LEFT_CHANGING_PANEL_PATH)
        if control:
            control.SetVisible(visible, forceUpdate=forceUpdate)

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#item_types_total_size")
    def get_item_types_total_size(self):
        return self.furniture_manager.total_group_size

    @ViewBinder.binding_collection(ViewBinder.BF_BindBool, "item_types_collection", "#toggle_selected")
    def get_toggle_selected(self, index):
        return index == self.toggle_index

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "item_types_collection", "#navigation_text")
    def get_reward_title(self, index):
        group = self.furniture_manager.group_list[index]
        return self.furniture_manager.group_configs[group]["display"]

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#price_info_total_size")
    def get_price_info_total_size(self):
        return len(self.price_list)

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "price_info_collection", "#price_detail_text")
    def get_price_detail_text(self, index):
        if len(self.price_list) == 0:
            return ""
        key = self.price_list[index]
        detail = self.prices[key]
        if "display" in detail:
            return detail["display"]
        return key

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "price_info_collection", "#price_detail_info_text")
    def get_price_detail_info_text(self, index):
        key = self.price_list[index]
        detail = self.prices[key]
        if "__text__" in detail:
            return detail["__text__"]
        if "lore" in detail:
            return "\n".join(detail["lore"])
        return ""

    @ViewBinder.binding(ViewBinder.BF_BindString, "#money_text")
    def get_money_text(self):
        return self.furniture_manager.money_text
