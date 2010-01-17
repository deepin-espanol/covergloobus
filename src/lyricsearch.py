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
import threading
import gobject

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
        if track.title != '' and track.artist != '':
            win = widgets.LyricWindow(_('Searching ...'), 'http://gloobus.net/')
            win.show_all()
            win.set_title(_('CoverGloobus Lyrics'))
            loader = LyricLoader(track,win, self.lyric_engines,
                self.lyrics_source, _('No lyrics found')) #todo more than one engine from config
            loader.start()
        else:
            win = widgets.LyricWindow(_('No song playing'), 'http://gloobus.net/')
            win.show_all()
            win.set_title(_('CoverGloobus Lyrics'))

    def load_tabs(self, track):
        if track.title != '' and track.artist != '':
            win = widgets.LyricWindow(_('Searching ...'), 'http://gloobus.net/')
            win.show_all()
            win.set_title(_('CoverGloobus Lyrics'))
            loader = LyricLoader(track,win, self.tab_engines,
                self.tabs_source, _('No tabs found')) #todo more than one engine from config
            loader.start()
        else:
            win = widgets.LyricWindow(_('No song playing'), 'http://gloobus.net/')
            win.show_all()
            win.set_title(_('CoverGloobus Lyrics'))

class LyricLoader(threading.Thread):
    def __init__(self, track, target, engines, source, bad, try_all=False):
        threading.Thread.__init__(self)
        self.track = track
        self.engines = engines
        self.source = source
        self.target = target
        self.bad = bad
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
            text = self.bad
        gobject.idle_add(self.target.set_text, text, url)

# ============================================================================ #
gobject.threads_init()
_ = gettext.gettext
