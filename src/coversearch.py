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

import common
import widgets

from common import c
from common import _

class CoverSearch:
	"""
		Covers searching and downloading class
	"""
	engine = None
	downloading = None
	config = None
	selected = None
	try_all = False
	custom = None
	update_cover = None
	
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
		self.selected = config.get("Covers", "name")
		self.try_all = config.getboolean("Covers","try_all")

	def search(self, artist, album):
		if artist == '' and album == '':
			return
		cover = None
		if self.custom:
			# search in custom directory first
			cover = self.custom_search(album, artist)
			if cover:
				return cover

		cover = self.cache_search(album, artist)
		if cover:
			return cover

		if self.downloading.count((artist, album)) > 0:
			c.debug("Already downloading this cover")
		else:
			self.downloading.append((artist, album))
			loader = CoverLoader(artist, album, self)
			loader.start()

	def custom_search(self, album, artist):
		# <album>
		# <artis>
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
		#for (art, alb) in self.downloading:
		#	if art == artist and alb == album:
		#		return True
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
		self.selected = search.selected
		self.temp_path = None;
		self.load = True
		self.load_lock = threading.Lock()

	def run(self):

		if not self.check_connection():
			return

		(fp, path) = tempfile.mkstemp(prefix="cg_tmp_")

		ext = None
		ext = self.engines[self.selected].get_cover(self.artist, self.album, fp)

		if not ext and self.search.try_all:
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
