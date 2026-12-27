# -*- coding: utf-8 -*-

class AutoConfig(object):
    def __init__(self, name, key, value, **kwargs):
        self.name = name
        self.key = key
        self.default = value
        self.__dict__.update(kwargs)

    def as_config(self, **kwargs):
        return self.__dict__


def get_config_by_value(modId, key, value, **kwargs):
    if isinstance(value, AutoConfig):
        return value.as_config(**kwargs)
    if isinstance(value, BaseConfig):
        return value.as_config(modId, key, **kwargs)
    name = "setting.{}.{}.name".format(modId, key)
    if isinstance(value, bool):
        return {"type": "toggle", "key": key, "name": name, "default": value}
    if isinstance(value, int):
        return {"type": "input", "key": key, "name": name, "default": value, "format": "int"}
    if isinstance(value, float):
        return {"type": "input", "key": key, "name": name, "default": value, "format": "float"}
    if isinstance(value, str):
        return {"type": "input", "key": key, "name": name, "default": value}
    if isinstance(value, dict):
        return {
    "type": "dict",
    "name": name,
    "key": key,
    "items": [get_config_by_value(modId + "." + key, _k, _v, **kwargs) for (_k, _v) in value.iteritems()]
    }
    if isinstance(value, (list, tuple, set)):
        return {
    "type": "list",
    "name": name,
    "key": key,
    "items": [get_config_by_value(modId + "." + key, str(i), _v, **kwargs) for (i, _v) in enumerate(value)]
    }


class BaseConfig(object):
    def as_config(self, modId, key, class_only=False):
        config = {
    "name": "setting.{}.{}.name".format(modId, key),
    "key": key,
    "type": "dict",
    "items": self.as_items(modId + "." + key, class_only=class_only)
    }
        return config

    def as_items(self, modId, class_only=False):
        items = []
        loaded_keys = set()
        cls = self.__class__
        for key in dir(cls):
            if key.startswith("_"):
                continue
            value = getattr(cls, key, None)
            if value is None:
                continue
            loaded_keys.add(key)
            this_config = get_config_by_value(modId, key, value)
            if this_config:
                items.append(this_config)
        if not class_only:
            for key in dir(self):
                if key.startswith("_"):
                    continue
                if key in loaded_keys:
                    continue
                value = getattr(self, key, None)
                if value is None:
                    continue
                loaded_keys.add(key)
                this_config = get_config_by_value(modId, key, value)
                if this_config:
                    items.append(this_config)
        return items

    def dump(self):
        return dict(((k, v.dump() if isinstance(v, BaseConfig) else v) for (k, v) in self.__dict__.iteritems() if not k.startswith("_")))

    def load_data(self, data):
        for key in data:
            if hasattr(self, key):
                value = getattr(self, key)
                if isinstance(value, BaseConfig):
                    value.load_data(data[key])
                else:
                    setattr(self, key, data[key])

    def reset(self):
        for key in self.__dict__:
            if key in self.__class__.__dict__:
                self.__dict__[key] = self.__class__.__dict__[key]

    def get(self, key, default=None):
        if key in self.__dict__:
            return self.__dict__[key]
        return default

    def set(self, key, value):
        if key in self.__dict__:
            setattr(self, key, value)


class SavableConfig(BaseConfig):
    _KEY = "config_data_key"

    def load(self):
        raise NotImplementedError

    def update_config(self, config):
        self.load_data(config)
        self.save()

    def save(self):
        raise NotImplementedError

    def as_mod_config(self, mod, modId=None, icon="textures/ui/op", permission=None, isglobal=False, callback=None, class_only=False):
        if modId is None:
            modId = mod.lower()
        category = {
    "name": "setting.{}.{}.name".format(modId, self.__class__.__name__.lower()),
    "key": self._KEY,
    "title": "setting.{}.{}.title".format(modId, self.__class__.__name__.lower()),
    "icon": icon,
    "items": self.as_items(modId, class_only=class_only)
    }
        if permission is not None:
            category["permission"] = permission
        if isglobal:
            category["global"] = isglobal
        if callback:
            category["callback"] = callback
        config = {"name": "setting.{}.name".format(modId), "mod": mod, "categories": [category]}
        return config
