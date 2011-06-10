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

from urllib import urlencode
from urllib2 import urlopen

from common import _
from common import c
from lyrics import GenericLyric

API = 'http://api.lololyrics.com/old/getLyric?'

class lololyrics(GenericLyric):

    __title__ = 'Lololyrics'
    __version__ = '0.1'
    __authors__ = 'Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = _('Download lyrics from Lololyrics.com')

    _url = ''

    def get(self, artist, title):
        url = API + urlencode({'artist': artist, 'track': title})
        c.debug('Lololyrics URL: ' + url)

        try:
            content = urlopen(self.url).read()
            if content[:2] == 'OK':
                index = content.find('http://')
                if index > -1:
                    lyrics = content[3:index]
                    self._url = content[index:]
                    index = self._url.find('http://', 10)
                    if index > -1:
                        self._url = self._url[index:]
                    return lyrics
        except:
            pass
        return None

    def get_webpage(self):
        return self._url
