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

import urllib
import urllib2
import re
import string
from common import c

class lyricsplugin():
    __name__ = 'lyricsplugin.com'
    __version__ = '0.1'
    __author__ = 'Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = 'API to load lyrics.mirkforce.net lyrics'
    
    URL = ""

    def get_data( self , artist, song ):
        artist_name = self.prepare(artist,True)
        song_name = self.prepare(song)
           
        self.URL = "http://www.lyricsplugin.com/wmplayer03/plugin/?artist=" + artist_name + "&title=" + song_name
        c.debug('lyricsplugin URL: ' + self.URL)
        try:
            web = urllib2.urlopen(self.URL)
            content = web.read()
            regexp = re.compile ('<div.+?id="lyrics".*?>(.*?)</div>',re.DOTALL)
            m = regexp.search(content)
            if m:
                lyric =  m.group(1)
                regexp = re.compile ('\s*?<br\s*?/>\s*',re.DOTALL)
                lyric = regexp.sub('\n', lyric)
                lyric = lyric.strip()
                #if re.match('^\s*$',lyric, re.DOTALL):
                if not lyric:
                    return None
                return lyric
        except:
            pass
        return None
        
        
    
    #====================== PREPARE ================================#
    def prepare(self, str, artist=False):
        s = str.decode('utf-8')
        if not artist:
            s = re.sub('[\[\(]\s*(live|bonus|feat|ft).*?[\]\)]', '', s)
        s = s.encode('utf-8')
        s = urllib.quote(s)
        return s
        
        
    #==================== GET WEBPAGE ============================= #
    def get_webpage(self):
        return self.URL
