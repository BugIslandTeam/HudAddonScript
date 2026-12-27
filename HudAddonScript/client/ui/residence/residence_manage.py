# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from HudAddonScript.client.manager.residence import ResidenceManager
from ....util.common import catch

compFactory = clientApi.GetEngineCompFactory()
Gamecomp = compFactory.CreateGame(clientApi.GetLevelId())
ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
ScreenNode = clientApi.GetScreenNodeCls()
BASEPATH = "/variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel"
OWNED_COLLECTION = "owned_res_items"

class residence_manage(ScreenNode):
    @catch
    def __init__(self, namespace, name, param):
        super(residence_manage, self).__init__(namespace, name, param)
        self.module = None
        self.resmgr = ResidenceManager()
        self.joined_list = self.resmgr.on_open_manage_ui()
        if param and isinstance(param, dict):
            self.module = param.get("module")

    def Create(self):
        pass

    @ViewBinder.binding(ViewBinder.BF_BindString, "#owned_residence_text")
    def owned_residence_text(self):
        return "拥有的领地 ({}/{})".format(self.resmgr.total_owned, self.resmgr.max_own)

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#can_create_new_residence")
    def can_create_new_residence(self):
        return self.resmgr.can_create_new

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "residence_manage.close")
    def cilck_close(self, args):
        clientApi.PopScreen()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "residence_manage.create_res")
    def button_create_res(self, args):
        if self.module:
            self.module.StartCreateResidenceEvent()
        clientApi.PopScreen()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "residence_manage.click_res")
    def button_click_res(self, args):
        collection_name = args["#collection_name"]
        index = args["#collection_index"]
        if collection_name == OWNED_COLLECTION:
            name = self.resmgr.owned[index]
            if self.module:
                self.module.TryToManageOwnedresidence(name)

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "residence_manage.click_tp")
    def button_click_tp(self, args):
        collection_name = args["#collection_name"]
        index = args["#collection_index"]
        if collection_name == OWNED_COLLECTION:
            name = self.resmgr.owned[index]
        else:
            name = self.joined_list[index]
        if self.module:
            self.module.ResidenceTeleportEvent(name)
        clientApi.PopScreen()

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, OWNED_COLLECTION, "#res_name")
    def get_owned_res_name(self, index):
        return self.resmgr.owned[index]

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#owned_res_size")
    def get_owned_num(self):
        return self.resmgr.total_owned

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "joined_res_items", "#res_name")
    def get_joined_res_owned_name(self, index):
        return self.joined_list[index]

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#joined_res_size")
    def get_hoined_num(self):
        return len(self.joined_list)
