# -*- coding: utf-8 -*-

from ...config.model.base import BaseConfig
from ...util.common import Singleton

class ReportTrackSetting(BaseConfig):
    __metaclass__ = Singleton
    track_type = None
    start_track = False
    handler_tracked = False
    tracked_player_index = "-"
    tracked_player_name = "#unknow"
    def __init__(self):
        self.track_type = None
        self.start_track = False
        self.handler_tracked = False
        self.tracked_player_index = "-"
        self.tracked_player_name = "#unknow"
