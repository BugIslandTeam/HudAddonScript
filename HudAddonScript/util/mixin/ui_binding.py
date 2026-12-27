# -*- coding: utf-8 -*-

class BindingCaller(object):
    def __init__(self, name, binding_flags, binding_name, callback):
        self.__name__ = name
        self.binding_flags = binding_flags
        self.binding_name = binding_name
        self.callback = callback

    def __call__(self, *args, **kwargs):
        if callable(self.callback):
            return self.callback(*args, **kwargs)
        return self.callback


class CollectionBindingCaller(BindingCaller):
    def __init__(self, name, binding_flags, collection_name, binding_name, callback):
        super(CollectionBindingCaller, self).__init__(name, binding_flags, binding_name, callback)
        self.collection_name = collection_name


class UiBindingMixin:
    def add_collection_binding(self, caller_name, binding_flags, collection_name, binding_name, callback):
        if not hasattr(self, caller_name):
            setattr(self, caller_name, CollectionBindingCaller(caller_name, binding_flags, collection_name, binding_name, callback))
            return True
        return False

    def add_binding(self, caller_name, binding_flags, binding_name, callback):
        if not hasattr(self, caller_name):
            setattr(self, caller_name, BindingCaller(caller_name, binding_flags, binding_name, callback))
            return True
        return False
