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

# todo: window as widget
# todo: remove windows if config changed
# todo: do something when song changes
# todo: automatic refreshing on/off
# todo: lyric caching (with on/off )
# todo: window constant size ???
# todo: if window is closed while thread download what happens?

import common
import widgets
import gettext
import threading
import gobject
from widgets import LyricWindow

class LyricSearch:
    def __init__(self, config):
        self.set_config(config)
        self.lyric_engines = {}
        self.tab_engines = {}
        self.windows = {
            'lyrics'  : None,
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
        self.conf_window = config.get("Lyrics","window")
        self.try_all = config.getboolean("Lyrics","try_all")

    def song_changed(self, track):
        pass

    def load_lyrics(self, track):
        self.load('lyrics', track)

    def load_tabs(self, track):
        self.load('tabs', track)

    def load(self, target, track):
        if self.conf_window == 'new':
            window = LyricWindow()
        elif self.conf_window == 'separate':
            if not self.windows[target]:
                self.windows[target] = LyricWindow()
            window = self.windows[target]
            window.connect('destroy', self.remove_window, target)
        elif self.conf_window == 'shared':
            if not self.windows['shared']:
                self.windows['shared'] = LyricWindow()
            window = self.windows['shared']
            window.connect('destroy', self.remove_window, 'shared')

        if target == 'lyrics':
            not_found = _('No lyrics found')
            window.set_title(_('CoverGloobus Lyrics'))
            engines = self.lyric_engines
            source = self.lyrics_source
        elif target == 'tabs':
            not_found = _('No tabs found')
            window.set_title(_('CoverGloobus Tabs'))
            engines = self.tab_engines
            source = self.tabs_source
        
        if track.title != '' and track.artist != '':
            window.set_text(_('Searching ...'), common.GLOOBUS_URL)
            loader = LyricLoader(track,window, engines,
                source, not_found, self.try_all)
            loader.start()
        else:
            window.set_text(_('No song playing'), common.GLOOBUS_URL)
        window.show_all()

    def remove_window(self, widget, target):
        self.windows[target] = None
        

class LyricLoader(threading.Thread):
    def __init__(self, track, window, engines, source, not_found, try_all=False):
        threading.Thread.__init__(self)
        self.track = track
        self.engines = engines
        self.source = source
        self.window = window
        self.not_found = not_found
        self.try_all = try_all

    def run(self):
        text = self.engines[self.source].get_data(self.track.artist,
            self.track.title)
        url = self.engines[self.source].get_webpage()
        
        if not text and self.try_all:
            for name, engine in self.engines.items():
                if name != self.source:
                    text = engine.get_data(self.track.artist, self.track.title)
                    url = engine.get_webpage()
                    if text:
                        break
        if not text:
            text = self.not_found
        gobject.idle_add(self.window.set_text, text, url)

# ============================================================================ #
gobject.threads_init()
_ = gettext.gettext
