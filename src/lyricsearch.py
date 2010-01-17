# Copyright (C) 2009-2010 Gloobus Developers
#
#This program is free software; you can redistribute it and/or
#modify it under the terms of the GNU General Public License
#as published by the Free Software Foundation; either version 2
#of the License, or (at your option) any later version.
#
#This program is distributed in the hope that it will be useful,
#but WITHOUT ANY WARRANTY; without even the implied warranty of
#MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#GNU General Public License for more details.
#
#You should have received a copy of the GNU General Public License
#along with this program; if not, write to the Free Software
#Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301, USA.

import common
import widgets
import gettext

class LyricSearch:
    def __init__(self, config):
        self.set_config(config)
        self.lyric_engines = {}
        self.tab_engines = {}
        self.windows = {
            'lyric'  : None,
            'tabs'   : None,
            'shared' : None
        }
        self._load_engines()

    def _load_engines(self):
        lyric_engines = common.get_lyric_engines()
        for name in lyric_engines:
            exec "from " + name + " import *"
            exec "engine = " + name + "()"
            self.lyric_engines[name] = engine

        tab_engines = common.get_tab_engines()
        for name in tab_engines:
            exec "from " + name + " import *"
            exec "engine = " + name + "()"
            self.tab_engines[name] = engine

    # ============================ PUBLIC METHODS =========================== #

    def set_config(self, config):
        self.config = config
        self.lyrics_source = config.get("Lyrics","name")
        self.tabs_source = config.get("Tabs","name")

    def song_changed(self, track):
        pass

    def load_lyrics(self, track):
        win = widgets.LyricWindow(_('Searching ...'), 'http://gloobus.net/')
        win.show_all()
        text = self.lyric_engines[self.lyrics_source].get_lyrics(track.artist, track.title)
        url = self.lyric_engines[self.lyrics_source].get_webpage()
        if not text:
            text = "\n " + _('No song playing') + "... \n\n";
        win.set_text(text, url)
        

    def load_tabs(self, track):
        pass

# ============================================================================ #

_ = gettext.gettext
