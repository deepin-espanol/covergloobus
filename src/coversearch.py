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

import gobject
import os
import threading
import tempfile
import shutil
import glob
import urllib2
import re

import common
import widgets

from common import c
from common import _

class CoverSearch:
    """
        Covers searching and downloading class
    """
    engines = None
    downloading = None
    config = None
    update_cover = None

    _location = True
    _pattern = None
    _engine = None
    _try_all = False

    def __init__(self, config):
        self.engines = {}
        self.downloading = []
        self.COVERS_PATH = common.CACHE_PATH + "covers/"
        if not os.path.exists(self.COVERS_PATH):
            os.mkdir(self.COVERS_PATH)

        self._load_engines()
        self.set_config(config)
        c.debug('COVERS SEARCH: init done')

    def _load_engines(self):
        """
            Loads all installed cover engines
        """
        c.debug('COVER SEARCH: loading engines')
        engines = common.get_cover_engines()
        for name in engines:
            exec "from " + name + " import *"
            exec "engine = " + name + "Search()"
            self.engines[name] = engine

    def set_config(self, config):
        self.config = config

        self._location = config.getboolean("Covers","search_location")
        if config.getboolean("Covers","search_custom"):
            self._pattern = config.getboolean("Covers","search_pattern")
        if config.getboolean("Covers","download"):
            self._engine = config.get("Covers","search_engine")
            self._try_all = config.getboolean("Covers","try_all")

    def search(self, track):
        if self._location and track.location != '':
            cover = self.location_search(track)
            if cover:
                return cover

        if self._pattern:
            cover = self.patter_search(track)
            if cover:
                return cover

        if track.artist and track.album:
            cover = self.cache_search(track.album, track.artist)
            if cover:
                return cover
            if self._engine:
                print self._engine
                if self.downloading.count((track.artist, track.album)) > 0:
                    c.debug("Already downloading this cover")
                else:
                    self.downloading.append((track.artist, track.album))
                    loader = CoverLoader(track.artist, track.album, self)
                    loader.start()
        return None

    def location_search(self, track):
        path = track.location
        if path.startswith('file://'):
            path = path[7:]
        path = os.path.dirname(path)
        if track.artist and track.album:
            pattern = '^(folder|cover|front|album|albumart|{0} - {1})\.(jpg|jpeg|png|gif)$'.format(track.artist, track.album)
        else:
            pattern = '^(folder|cover|front|album|albumart\.(jpg|jpeg|png|gif)$'
        reg = re.compile(pattern, re.I)
        for file in os.listdir(path):
            if reg.match(file):
                return path+'/'+file
        return None

    def pattern_search(self, track):
        # <album>
        # <artis>
        # <location>
        path = self._pattern

        if path.find('<artist>') > -1:
            path = path.replace('<artist>', track.artist)
        if path.find('<album>') > -1:
            path = path.replace('<album>', track.album)
        if path.find('<location>') > -1:
            path = path.replace('<location>', track.location)

        if os.path.exists(path):
            return path
        return None

    def cache_search(self, album, artist):
        prefix = artist.lower()+"-"+album.lower()
        prefix = prefix.replace(" ", "_")
        for path in glob.glob( os.path.join(self.COVERS_PATH, prefix+'.*') ):
            c.debug("Cover found in cache: " + path)
            return path
        return None

    def set_cover(self, artist, album , temp_path, ext):
        if temp_path:
            path = artist.lower()+"-"+album.lower() + '.' + ext
            path = self.COVERS_PATH + path.replace(" ", "_")
            shutil.move(temp_path, path)
            self.update_cover(artist, album, path)
        else:
            c.debug("Failed to load cover")
            # add search to failed list to prevent other download tryes ?
        self.downloading.remove((artist, album))

    def check_downloading(self, artist, album):
        if self.downloading.count((artist, album)) > 0:
            return True
        return False

    def set_updater(self, updater):
        self.update_cover = updater


class CoverLoader(threading.Thread):
    def __init__(self, artist, album, search):
        threading.Thread.__init__(self)
        self.artist = artist
        self.album = album
        self.search = search
        self.engines = search.engines
        self.selected = search._engine
        self.temp_path = None;
        self.load = True
        self.load_lock = threading.Lock()

    def run(self):

        if not self.check_connection():
            return

        (fp, path) = tempfile.mkstemp(prefix="cg_tmp_")

        ext = None
        ext = self.engines[self.selected].get_cover(self.artist, self.album, fp)

        if not ext and self.search._try_all:
            for name, engine in self.engines.items():
                if name != self.selected:
                    ext = self.engines[name].get_cover(self.artist, self.album, fp)
                if ext:
                    break

        os.close(fp)

        if(ext):
            gobject.idle_add(self.search.set_cover, self.artist, self.album, path, ext)
        else:
            os.remove(path)

    def check_connection(self):
        try:
            connection = urllib2.urlopen('http://www.google.com/robots.txt')
            connection.close()
            return True
        except:
            c.warning(_("No internet connection"))
            return False
