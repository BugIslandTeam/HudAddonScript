# -*- coding: utf-8 -*-

import time
from HudAddonScript.util.common import Singleton

TOTALLIVETIME = 30

class ScoreBoardManager(object):
    __metaclass__ = Singleton
    def __init__(self):
        self.title = ""
        self.lines = []
        self.__left_time = -1
        self.__life_ends = 0

    def reborn(self, left_time=-1):
        self.__left_time = left_time
        if self.__left_time:
            self.__life_ends = time.time() + self.__left_time

    def change_title(self, title):
        self.title = title

    def change_line(self, index, text):
        if index < self.total:
            self.lines[index] = text
        elif index == self.total:
            self.lines.append(text)

    def init_lines(self, lines):
        del self.lines[:]
        for line in lines:
            self.lines.append(line)

    def init_all(self, title=None, lines=None, live_time=-1, **kwargs):
        if title:
            self.change_title(title)
        if lines:
            self.init_lines(lines)
        self.reborn(live_time)

    def clear(self):
        del self.lines[:]
        self.reborn()

    @property
    def visible(self):
        if self.__left_time > 0:
            return self.__life_ends >= time.time()
        return True

    @property
    def total(self):
        return len(self.lines)

    def get_line_by_index(self, index):
        if index < self.total:
            return self.lines[index]
        return "not found"
