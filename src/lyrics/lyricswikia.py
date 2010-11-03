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

import re

from string import capwords
from urllib2 import quote
from urllib2 import urlopen

from common import _
from common import c
from common import html_unescape
from lyrics import GenericLyric

class lyricswikia(GenericLyric):

    __title__ = 'LyricsWikia'
    __version__ = '0.1.3'
    __authors__ = 'BadChoice <guitarboy000@gmail.com>, Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = _('Download lyrics from Lyrics.Wikia.com')

    url = ""

    def get_data(self, artist, song):
        artist = capwords(artist.replace('.','.  ')).replace('.  ','.')
        artist = quote(artist.replace(" ","_").encode('utf-8'))
        song = capwords(song.replace('.','.  ')).replace('.  ','.')
        song = quote(song.replace(" ","_").encode('utf-8'))

        self.url = "http://lyrics.wikia.com/" + artist + ":" + song
        c.debug('lyrics.wikia URL: ' + self.url)
        webcode = urlopen(self.url).read()

        #<div class='lyricbox'>  ==> Lyric start
        #(.*)                    ==> Lyric itself with some divs
        #(?:<!--(.*?)<p>)        ==> End of the lyric
        regexp = re.compile ("<div\s+class='lyricbox'>(.*)(?:<!--.*?<p>)",re.DOTALL)
        m = regexp.search(webcode)

        if m:
            lyric = m.group(1).replace("<br />", "\n")

            #(?:<div.*>)         ==> Leading divs
            #(.*)                ==> Finally the lyric
            regexp = re.compile ("(?:<div.*>)(.*)",re.DOTALL)
            m = re.search(regexp, lyric)
            if m:
                lyric =  m.group(1)

            lyric = html_unescape(lyric)
            lyric = re.sub('</?.+?>', '', lyric)
            return lyric
        else:
            return None

    def get_webpage(self):
        return self.url
