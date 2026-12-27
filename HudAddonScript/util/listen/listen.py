# -*- coding: utf-8 -*-

class UnknowEvent(Exception):
    pass


class EventPriority:
    MONITOR = 0
    LOWEST = 2
    LOW = 4
    NORMAL = 6
    HIGH = 8
    HIGHEST = 10


class Listen:
    class CallableStr(str):
        def __call__(self, event_class, priority=0):
            return Listen.on(event_class, _type=self, priority=priority)

    server = CallableStr("server")
    minecraft = CallableStr("minecraft")
    mc = CallableStr("minecraft")
    client = CallableStr("client")
    @staticmethod
    def on(event_class, _type="minecraft", priority=0):
        event_name = event_class if isinstance(event_class, str) else event_class.__name__
        def decorator(func):
            func.listen_type = _type
            func.listen_event = event_name
            func.listen_priority = priority
            return func

        return decorator
