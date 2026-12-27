# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from HudAddonScript.util.common import catch

compFactory = clientApi.GetEngineCompFactory()
gameComp = compFactory.CreateGame(clientApi.GetLevelId())
ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
ScreenNode = clientApi.GetScreenNodeCls()
BASEPATH = "/variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel"
TIP_LABLE_PATH = BASEPATH + "/content/tip/content/tip_panel/tip"
EDIT_BOX_PATH = BASEPATH + "/content/main_content/main_screen_content/message/input"
HORNBASEPATH = BASEPATH + "/horns"

class horn_editor(ScreenNode):
    @catch
    def __init__(self, namespace, name, param):
        super(horn_editor, self).__init__(namespace, name, param)
        self.module = None
        self.config = {}
        self.dropdown_open = False
        self.horns = []
        self.total_horn_size = 0
        self.selected = 0
        self.horns_detail = {}
        if param and isinstance(param, dict):
            self.module = param.get("module")
            self.config = param.get("settings")
            for horn in self.config["horns"]:
                key = horn["key"]
                self.horns_detail[key] = horn
                self.horns.append(key)
            self.total_horn_size = len(self.horns)

    @catch
    def Create(self):
        text = self.config.get("uiinfo")
        if text:
            self.GetBaseUIControl(TIP_LABLE_PATH).asLabel().SetText(text)

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "horn_editor.close")
    def cilck_close(self, args):
        clientApi.PopScreen()

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.preview_horn")
    def cilck_preview_horn(self, args):
        text = self.GetBaseUIControl(EDIT_BOX_PATH).asTextEditBox().GetEditText().strip()
        if text != "":
            self.Preview(text)

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.send_horn")
    def cilck_send_horn(self, args):
        text = self.GetBaseUIControl(EDIT_BOX_PATH).asTextEditBox().GetEditText().strip()
        if text != "" and self.module:
            self.module.sendHorn(text, self.horns[self.selected])
            clientApi.PopScreen()

    @ViewBinder.binding(ViewBinder.BF_BindString, "#selected_horn_toggle_label")
    def selected_horn_toggle_label(self):
        return self.horns_detail[self.horns[self.selected]]["display"]

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "selected_horn_dropdown")
    def on_click_selected_horn_dropdown(self, args):
        state = args["state"]
        if state:
            self.dropdown_open = True
        return ViewRequest.Refresh

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#selection_enabled")
    def selection_enabled(self):
        return True

    @ViewBinder.binding(ViewBinder.BF_BindBool, "#selected_horn_dropdown")
    def selected_horn_dropdown(self):
        return self.dropdown_open

    @ViewBinder.binding(ViewBinder.BF_ToggleChanged, "on_select_toggle_change")
    def on_select_toggle_change(self, args):
        state = args["state"]
        index = args["index"]
        if state:
            self.selected = index
            self.dropdown_open = False
        return ViewRequest.Refresh

    @ViewBinder.binding_collection(ViewBinder.BF_BindBool, "horn_items", "#get_select_toggle_state")
    def get_select_toggle_state(self, index):
        return index == self.selected

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#horn_items_size")
    def horn_items_size(self):
        return self.total_horn_size

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "horn_items", "#horn_name")
    def horn_name(self, index):
        return self.horns_detail[self.horns[index]]["display"]

    def Preview(self, message):
        selected = self.horns[self.selected]
        item = self.horns_detail[selected]
        anim = item["type"]
        texture = item.get("icon", "textures/ui/barely_visible_creeper")
        background = item.get("background", "textures/ui/effect_background")
        baseControl = self.GetBaseUIControl(HORNBASEPATH)
        hornControl = baseControl.GetChildByName("horning")
        if hornControl:
            self.RemoveChildControl(hornControl)
        hornControl = self.CreateChildControl("horn.{}".format(anim), "horning", baseControl, False)
        if hornControl:
            control = hornControl.GetChildByPath("/icon_panel/icon")
            if control:
                control.asImage().SetSprite(texture)
            control = hornControl.GetChildByPath("/text_panel/label/bg")
            if control:
                control.asImage().SetSprite(background)
            control = hornControl.GetChildByPath("/text_panel/label")
            if control:
                control.asLabel().SetText(message)
        self.UpdateScreen()
