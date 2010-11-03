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
import os

from datetime import datetime

from random import randint

from urllib2 import Request
from urllib2 import quote
from urllib2 import urlopen

from xml.dom import minidom

from common import _
from common import c
from common import config
from common import CACHE_PATH
from lyrics import GenericLyric

#AGENTS = (
#    'Opera/9.80 (X11; Linux x86_64; U; en) Presto/2.5.27 Version/10.60',
#    'Mozilla/5.0 (X11; U; Linux x86_64; en-US; rv:1.9.2.11) Gecko/20101019 Firefox/3.6.11',
#    'Mozilla/5.0 (X11; U; Linux x86_64; en-US) AppleWebKit/534.3 (KHTML, like Gecko) Chrome/6.0.472.62 Safari/534.3'
#)

#AGENT = 'Mozilla/5.0 (X11; U; Linux x86_64; en-US; rv:1.9.2.11) Gecko/20101019 Firefox/3.6.11'

#KEY_PATH = CACHE_PATH + 'lyricsfly.key'

class lyricsfly(GenericLyric):

    __title__ = 'LyricsFly'
    __version__ = '0.1.1'
    __authors__ = 'Jaap Broekhuizen <jaapz.b@gmail.com>, Jordi Hernandez <guitarboy000@gmail.com>'
    __desc__ = _('Download lyrics from LyricsFly.com')

    url = ""
#    key = '0f7357b9eb18e9577-temporary.API.access'
#    key = None

#    def __init__(self):
#        if os.path.exists(KEY_PATH):
#            c.debug('opening key')
#            with open(KEY_PATH) as f:
#                year, week, day, key = f.read().split('|')
#                nyear, nweek, nday = datetime.now().isocalendar()
#                if int(year) > nyear or int(week) > nweek or int(day) > nday:
#                    self._get_key()
#                else:
#                    self.key = key
#        if not self.key:
#            c.debug('downloading key')
#            self._get_key()

#    def _get_key(self):
#        req = Request('http://lyricsfly.com/api/key.php?id_key')
#        req.add_header('User-agent', AGENT)
#        req.add_header('Referer', 'http://lyricsfly.com/')
#        try:
#            self.key = urlopen(req).read()
#            c.debug('lyricsfly.com key: ' + self.key)
#            with open(KEY_PATH, 'w+') as f:
#                year, week, day = datetime.now().isocalendar()
#                f.write(str(year) +'|'+ str(week) +'|'+ str(day) +'|'+ self.key)
#        except Exception as e:
#            c.debug("Error downloading key: " + str(e))

    def get_data(self, artist, song):
#        if not self.key:
#            return None
        key = config.get('Lyrics', 'lyricsfly_key')

        artist = quote(artist.encode('utf-8'))
        song = quote(song.encode('utf-8'))

        self.url = "http://api.lyricsfly.com/api/api.php?i="+key+"&a="+artist+"&t="+song
        c.debug('LyricsFly URL: ' + self.url)

        try:
#            req = Request(self.url)
#            req.add_header('User-agent', AGENT)
#            req.add_header('Referer', 'http://lyricsfly.com/')
#            content = urlopen(req).read()
            content = urlopen(self.url).read()
            xml = minidom.parseString(content)
            lyric = xml.getElementsByTagName("tx")[0].childNodes[0].nodeValue
            lyric = lyric.replace('\n', '').replace('[br]', '\n')
            return lyric
        except:
            pass
        return None

    def get_webpage(self):
        self.url
