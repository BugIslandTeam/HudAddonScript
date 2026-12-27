# -*- coding: utf-8 -*-

import re
import time
from HudAddonScript.util.common import Singleton, get_time_counter

counter_pattern = re.compile("@counter{(?P<seconds>\\d*?)}")
class Countdown(object):
    def __init__(self, seconds, start, end):
        self.init_time = time.time()
        self.seconds = seconds
        self.start_pos = start
        self.end_pos = end

    def __repr__(self):
        left = (self.init_time + self.seconds) - time.time()
        return get_time_counter(left)


class GameHudManager(object):
    __metaclass__ = Singleton
    def __init__(self):
        self.lines = []
        self.visible = False

    @property
    def total(self):
        return len(self.lines)

    def init_lines(self, lines):
        del self.lines[:]
        for line in lines:
            self.lines.append(self.compile_line(line))

    def clear(self):
        del self.lines[:]

    def update_line(self, index, line):
        """正常更新返回True，更新了新的行返回False"""
        if index < self.total:
            self.lines[index] = self.compile_line(line)
            return True
        self.lines.append(self.compile_line(line))
        return False

    def compile_line(self, line):
        match = counter_pattern.finditer(line, re.I)
        counters = []
        for result in match:
            seconds = int(result.groupdict()["seconds"])
            start = result.start()
            end = result.end()
            counter = Countdown(seconds, start, end)
            counters.append(counter)
        if counters:
            return {"line": line, "counters": counters}
        return line

    def format(self, content):
        line = content["line"]
        counters = content["counters"]
        offset = 0
        for counter in counters:
            this = str(counter)
            line = line[:counter.start_pos + offset] + this + line[counter.end_pos + offset:]
            offset += (len(this) - counter.end_pos) + counter.start_pos
        return line

    def get_line_by_index(self, index):
        if index < self.total:
            content = self.lines[index]
            if isinstance(content, (str, basestring)):
                return content
            if isinstance(content, dict):
                return self.format(content)
        return ""
