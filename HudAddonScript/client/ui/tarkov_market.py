# -*- coding: utf-8 -*-

import weakref
import mod.client.extraClientApi as clientApi
from HudAddonScript.client.module.TarkovMarketModule import MarketConfig
from HudAddonScript.client.manager.utils import get_item_item_id_aux, get_hover_text, get_durability_visible, get_durability_total_amount, get_durability_current_amount
from HudAddonScript.util.common import catch

compFactory = clientApi.GetEngineCompFactory()
gameComp = compFactory.CreateGame(clientApi.GetLevelId())
ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
ScreenNode = clientApi.GetScreenNodeCls()
BASEPATH = "/variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel"
SELECTED_ITEM_DETAILS_PATH = BASEPATH + "/selected_item_details"

class tarkov_market(ScreenNode):
    @catch
    def __init__(self, namespace, name, param):
        super(tarkov_market, self).__init__(namespace, name, param)
        self.module = None
        self._need_update = False
        self.market_cfg = MarketConfig()
        self._opening_slot = 0
        self._items = {}
        self._total_items = 0
        self.showing_detail = -1
        self._hover_text_cache = ""
        self._hover_selection = -1
        self._using_touch = compFactory.CreatePlayerView(clientApi.GetLocalPlayerId()).GetToggleOption("INPUT_MODE") == 1
        if param and isinstance(param, dict):
            if "module" in param:
                module = param["module"]
                if isinstance(module, weakref.ProxyTypes):
                    self.module = module
                else:
                    self.module = weakref.proxy(param["module"])
            if "settings" in param:
                self.LoadConfig(param["settings"], init=True)

    def UpdateNode(self):
        self._need_update = True

    def Update(self):
        if self._need_update:
            self._need_update = False
            self.UpdateScreen()

    @catch
    def LoadConfig(self, config, init=False):
        if "slot" in config:
            slot = config["slot"]
            self._opening_slot = self.market_cfg.sorted_slots.index(slot)
        self._items.clear()
        if "items" in config:
            for (index, item) in enumerate(config["items"]):
                icon = item["info"]["icon"]
                if icon in MarketConfig.ITEMNAMETABLE:
                    icon = MarketConfig.ITEMNAMETABLE[icon]
                self._items[index] = {
    "key": item["item"],
    "name": item["info"]["display"].replace("&", "§"),
    "item": {
    "newItemName": icon,
    "newAuxValue": item["info"].get("data", 0),
    "userData": {"display": {"Name": {"__type__": 8, "__value__": "§r" + item["info"]["display"].replace("&", "§")}}}
    }
    }
                if "enchants" in item["info"]:
                    self._items[index]["item"]["userData"]["ench"] = list(({"id": {"__type__": 2, "__value__": int(enid)}, "lvl": {"__type__": 2, "__value__": int(enlvl)}} for (enid, enlvl) in item["info"]["enchants"].items()))
                if "damage" in item["info"]:
                    self._items[index]["item"]["userData"]["Damage"] = {"__type__": 3, "__value__": item["info"]["damage"]}
                if "lore" in item["info"]:
                    self._items[index]["item"]["userData"]["display"]["Lore"] = list(({"__type__": 8, "__value__": "§r" + x.replace("&", "§")} for x in item["info"]["lore"]))
                if "price" in item and item["price"]:
                    self._items[index]["price"] = sorted(list(((int(k), v) for (k, v) in item["price"].items())), key=lambda d: d[0])
            self._total_items = len(self._items)
        if not init:
            self.showing_detail = -1
            self._hover_selection = -1
            self.UpdateNode()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.close_node")
    def cilck_close(self, args=None):
        self.SetRemove()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.buy_item")
    def buy_item(self, args):
        index = args["#collection_index"]
        if self.module:
            item = self._items[index]["key"]
            if "price" in self._items[index]:
                price = self._items[index]["price"][0][0]
                self.module.buyItem(item, price)

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.consign_item")
    def consign_item(self, args):
        if self.module:
            self.module.openToSell()
        self.cilck_close()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.check_orders")
    def check_orders(self, args):
        if self.module:
            self.module.getMyOrders()
        self.cilck_close()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.upgrade_market")
    def upgrade_market(self, args):
        if self.module:
            self.module.useUpgrade()
        self.cilck_close()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.show_detail")
    def show_detail(self, args):
        index = args["#collection_index"]
        if self.showing_detail == index:
            self.showing_detail = -1
        else:
            self.showing_detail = index
        self.UpdateNode()

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#sold_item_size")
    def sold_item_size(self):
        return self._total_items

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#item_types_size")
    def item_types_size(self):
        return self.market_cfg.total_slot

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#detail_size")
    def detail_size(self):
        if self.showing_detail >= 0 and "price" in self._items[self.showing_detail]:
            return len(self._items[self.showing_detail]["price"]) - 1
        return 0

    @ViewBinder.binding_collection(ViewBinder.BF_BindBool, "item_types", "#toggle_selected")
    def get_toggle_state(self, index):
        return self._opening_slot == index

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "item_types", "#navigation_text")
    def get_navigation_text(self, index):
        slot = self.market_cfg.sorted_slots[index]
        return self.market_cfg.slots[slot]["display"]

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "left_navigation_toggle")
    def on_left_navigation_toggle_change(self, args):
        index = args["index"]
        if index == self._opening_slot:
            return ViewRequest.Nothing
        if self.module:
            newType = self.market_cfg.sorted_slots[index]
            self.module.changeSelectType(newType)
        return ViewRequest.Refresh

    @ViewBinder.binding_collection(ViewBinder.BF_BindInt, "solding_items", "#item_id_aux")
    def solding_item_id_aux(self, index):
        return get_item_item_id_aux(self._items[index]["item"])

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "solding_items", "#item_name")
    def solding_item_name(self, index):
        return self._items[index]["name"]

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "solding_items", "#item_price")
    def solding_item_price(self, index):
        if "price" in self._items[index]:
            return str(self._items[index]["price"][0][0])
        return "0"

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "solding_items", "#item_count")
    def solding_item_count(self, index):
        if "price" in self._items[index]:
            return str(self._items[index]["price"][0][1])
        return "0"

    @ViewBinder.binding_collection(ViewBinder.BF_BindBool, "solding_items", "#detail_visible")
    def solding_item_detail_visible(self, index):
        if index == self.showing_detail and "price" in self._items[self.showing_detail] and len(self._items[self.showing_detail]["price"]) > 1:
            return True
        return False

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "item_detail_collection", "#item_price")
    def item_detail_collection_price(self, index):
        if self.showing_detail >= 0 and "price" in self._items[self.showing_detail]:
            return str(self._items[self.showing_detail]["price"][index + 1][0])
        return "-"

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "item_detail_collection", "#item_count")
    def item_detail_collection_count(self, index):
        if self.showing_detail >= 0 and "price" in self._items[self.showing_detail]:
            return str(self._items[self.showing_detail]["price"][index + 1][1])
        return "-"

    def GetPopUp(self, *message):
        self._hover_selection = -1
        self._hover_text_cache = "\n".join(message)
        self.showHoverText()
        self.UpdateNode()

    def Create(self):
        control = self.GetBaseUIControl(SELECTED_ITEM_DETAILS_PATH)
        if control:
            control.SetVisible(False)

    def showHoverText(self):
        control = self.GetBaseUIControl(SELECTED_ITEM_DETAILS_PATH)
        if control:
            control.SetVisible(True)
            control.SetAlpha(1.0)
            control.resetAnimation()

    @ViewBinder.binding(ViewBinder.BF_ButtonClick, "button.container_slot_hovered")
    def container_slot_hovered(self, args):
        if self._using_touch:
            index = args["#collection_index"]
            self._hover_selection = index
            self.showHoverText()
            self.UpdateNode()

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "solding_items", "#hover_text")
    def solding_items_hover_text(self, index):
        item = self._items[index]["item"]
        hover_text = get_hover_text(item)
        return hover_text

    @ViewBinder.binding_collection(ViewBinder.BF_BindBool, "solding_items", "#item_durability_visible")
    def item_durability_visible(self, index):
        item = self._items[index]["item"]
        return get_durability_visible(item)

    @ViewBinder.binding_collection(ViewBinder.BF_BindInt, "solding_items", "#item_durability_total_amount")
    def item_durability_total_amount(self, index):
        item = self._items[index]["item"]
        return get_durability_total_amount(item)

    @ViewBinder.binding_collection(ViewBinder.BF_BindInt, "solding_items", "#item_durability_current_amount")
    def item_durability_current_amount(self, index):
        item = self._items[index]["item"]
        return get_durability_current_amount(item)

    @ViewBinder.binding(ViewBinder.BF_BindString, "#selected_hover_text")
    def selected_hover_text(self):
        if self._hover_selection >= 0:
            item = self._items[self._hover_selection]["item"]
            hover_text = get_hover_text(item)
            if hover_text != "":
                self._hover_text_cache = hover_text
        return self._hover_text_cache

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#using_touch")
    def is_using_touch(self):
        return self._using_touch
