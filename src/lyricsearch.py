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

# todo: lyric caching (with on/off )
# todo: window constant size ???

import gettext
import gobject
import os
import re
import string
import threading

import common
import widgets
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
        if self.conf_window == 'new':
            if self.windows['lyrics']:
                self.windows['lyrics'].destroy()
            if self.windows['tabs']:
                self.windows['tabs'].destroy()
            if self.windows['shared']:
                self.windows['shared'].destroy()
        elif self.conf_window == 'personal':
            if self.windows['shared']:
                self.windows['shared'].destroy()
        elif self.conf_window == 'shared':
            if self.windows['lyrics']:
                self.windows['lyrics'].destroy()
            if self.windows['tabs']:
                self.windows['tabs'].destroy()
        self.try_all = config.getboolean("Lyrics","try_all")
        self.widget = config.getboolean('Lyrics', 'widget')
        self.refresh = config.getboolean('Lyrics', 'refresh')
        self.cache = config.getboolean('Lyrics', 'cache')
        #self.cache_time = config.getint('Lyrics', 'cache_time')

    def song_changed(self, track):
        if self.refresh:
            if self.windows['lyrics']:
                self.load('lyrics', track)
            if self.windows['tabs']:
                self.load('tabs', track)

    def load_lyrics(self, track):
        self.load('lyrics', track)

    def load_tabs(self, track):
        self.load('tabs', track)

    def load(self, target, track):
        if self.conf_window == 'new':
            window = LyricWindow()
            window.connect('destroy', self.remove_window, None)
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

        window.set_widget(self.widget)
        if window.loader:
            self.remove_window(window,None)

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
                source, not_found, self.try_all, self.cache, target)
            window.set_loader(loader)
            loader.start()
        else:
            window.set_text(_('No song playing'), common.GLOOBUS_URL)
        window.show_all()

    def remove_window(self, widget, target):
        widget.loader.load_lock.acquire()
        widget.loader.load = False
        widget.loader.load_lock.release()
        if target:
            self.windows[target] = None
        

class LyricLoader(threading.Thread):
    def __init__(self, track, window, engines, source, not_found, try_all, cache, target):
        threading.Thread.__init__(self)
        self.track = track
        self.engines = engines
        self.source = source
        self.window = window
        self.not_found = not_found
        self.try_all = try_all
        self.cache = cache
        #self.cache_time = cache_time
        self.target = target

        self.load = False
        self.load_lock = threading.Lock()

    def run(self):
        text = self.check_cache()
        if text:
            url = common.GLOOBUS_URL
        else:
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
        else:
            self.save_cache(text)
        
        self.load_lock.acquire()
        if self.load:
            gobject.idle_add(self.window.set_text, text, url)
        self.load_lock.release()

    def check_cache(self):
        if self.cache:
            PATH = common.CACHE_PATH + self.target + '/'
            filename = self.prepare(self.track.artist) + ' - ' + self.prepare(self.track.title)
            if os.path.exists(PATH+filename):
                f = open(PATH+filename, 'r')
                data = f.read()
                f.close()
                return data
        return None

    def save_cache(self, data):
        if self.cache:
            PATH = common.CACHE_PATH + self.target + '/'
            if not os.path.exists(PATH):
                os.mkdir(PATH)
            filename = self.prepare(self.track.artist) + ' - ' + self.prepare(self.track.title)
            f = open(PATH+filename, 'w')
            f.write(data)
            f.close()

    def prepare(self, str, artist=False):
        s = str.decode('utf-8')
        s = s.lower()
        if artist:
            s = re.sub('^the\s*', '', s)
        s = re.sub('[\[\(]\s*(live|bonus|feat|ft).*?[\]\)]', '', s)
        s = s.encode('utf-8')
        s = s.translate(string.maketrans('',''), string.punctuation + ' -')
        return s

# ============================================================================ #
gobject.threads_init()
_ = gettext.gettext
