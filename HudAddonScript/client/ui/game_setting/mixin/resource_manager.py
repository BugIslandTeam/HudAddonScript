# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from HudAddonScript.client.settings.game_setting import ResourceManager

ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
class ResourceManagerMixin:
    resource_manager = ResourceManager()
    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.resourcepack_move_up")
    def resourcepack_move_up(self, args):
        collection = args["#collection_name"]
        index = args["#collection_index"]
        if collection == "enabled_resourcepack_item" and self.resource_manager.total_enabled > index > 0:
            (self.resource_manager.enabled_resources[index], self.resource_manager.enabled_resources[index - 1]) = (self.resource_manager.enabled_resources[index - 1], self.resource_manager.enabled_resources[index])

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.resourcepack_move_down")
    def resourcepack_move_down(self, args):
        collection = args["#collection_name"]
        index = args["#collection_index"]
        if collection == "enabled_resourcepack_item" and (self.resource_manager.total_enabled - 1) > index >= 0:
            (self.resource_manager.enabled_resources[index], self.resource_manager.enabled_resources[index + 1]) = (self.resource_manager.enabled_resources[index + 1], self.resource_manager.enabled_resources[index])

    @ViewBinder.binding(ViewBinder.BF_ButtonClickUp, "button.resourcepack_delete")
    def resourcepack_delete(self, args):
        collection = args["#collection_name"]
        index = args["#collection_index"]
        if collection == "enabled_resourcepack_item":
            pack = self.resource_manager.enabled_resources.pop(index)
            self.resource_manager.disabled_resources.insert(0, pack)
            self.UpdateNode()
        elif collection == "disabled_resourcepack_item":
            if len(self.resource_manager.enabled_resources) < self.resource_manager.limit:
                pack = self.resource_manager.disabled_resources.pop(index)
                self.resource_manager.enabled_resources.append(pack)
                self.UpdateNode()
        else:
            pack = self.resource_manager.more_resources[index]
            if self.module:
                self.module.LoadMoreResourcepack(pack)
            self.close_node()

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#enabled_resourcepack_item_size")
    def enabled_resourcepack_item_size(self):
        return self.resource_manager.total_enabled

    @ViewBinder.binding(ViewBinder.BF_BindString, "#enabled_resourcepack_num")
    def enabled_resourcepack_num(self):
        return "({})".format(self.resource_manager.total_enabled)

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "enabled_resourcepack_item", "#last_button_text_binding")
    def enabled_last_button_text(self, index):
        return "移除"

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "enabled_resourcepack_item", "#info_text")
    def enabled_info_text(self, index):
        if index < 0 or index >= len(self.resource_manager.enabled_resources):
            return ""
        key = self.resource_manager.enabled_resources[index]
        if key in self.resource_manager.resource_configs:
            config = self.resource_manager.resource_configs[key]
            return config["name"] + "\n" + config["description"]
        return ""

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "enabled_resourcepack_item", "#icon_texture")
    def enabled_icon_texture(self, index):
        key = self.resource_manager.enabled_resources[index]
        if key in self.resource_manager.resource_configs:
            config = self.resource_manager.resource_configs[key]
            return config["icon"]
        return "textures/ui/barely_visible_creeper"

    @ViewBinder.binding_collection(ViewBinder.BF_BindBool, "enabled_resourcepack_item", "#up_button_enabled")
    def up_button_enabled(self, index):
        return index > 0

    @ViewBinder.binding_collection(ViewBinder.BF_BindBool, "enabled_resourcepack_item", "#down_button_enabled")
    def down_button_enabled(self, index):
        return index < (self.resource_manager.total_enabled - 1)

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#disabled_resourcepack_item_size")
    def disabled_resourcepack_item_size(self):
        return self.resource_manager.total_disabled

    @ViewBinder.binding(ViewBinder.BF_BindString, "#disabled_resourcepack_num")
    def disabled_resourcepack_num(self):
        return "({})".format(self.resource_manager.total_disabled)

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "disabled_resourcepack_item", "#last_button_text_binding")
    def disabled_last_button_text(self, index):
        return "激活"

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "disabled_resourcepack_item", "#info_text")
    def disabled_info_text(self, index):
        key = self.resource_manager.disabled_resources[index]
        if key in self.resource_manager.resource_configs:
            config = self.resource_manager.resource_configs[key]
            return config["name"] + "\n" + config["description"]
        return ""

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "disabled_resourcepack_item", "#icon_texture")
    def disabled_icon_texture(self, index):
        key = self.resource_manager.disabled_resources[index]
        if key in self.resource_manager.resource_configs:
            config = self.resource_manager.resource_configs[key]
            return config["icon"]
        return "textures/ui/barely_visible_creeper"

    @ViewBinder.binding(ViewBinder.BF_BindInt, "#more_resourcepack_item_size")
    def more_resourcepack_item_size(self):
        return self.resource_manager.total_more

    @ViewBinder.binding(ViewBinder.BF_BindString, "#more_resourcepack_num")
    def more_resourcepack_num(self):
        return "({})".format(self.resource_manager.total_more)

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "more_resourcepack_item", "#last_button_text_binding")
    def more_last_button_text(self, index):
        return "获取"

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "more_resourcepack_item", "#info_text")
    def more_info_text(self, index):
        key = self.resource_manager.more_resources[index]
        if key in self.resource_manager.resource_configs:
            config = self.resource_manager.resource_configs[key]
            return config["name"] + "\n" + config["description"]
        return ""

    @ViewBinder.binding_collection(ViewBinder.BF_BindString, "more_resourcepack_item", "#icon_texture")
    def more_icon_texture(self, index):
        key = self.resource_manager.more_resources[index]
        if key in self.resource_manager.resource_configs:
            config = self.resource_manager.resource_configs[key]
            return config["icon"]
        return "textures/ui/barely_visible_creeper"
