#!/usr/bin/env python

import urllib
import urllib2
import re
import lyrics
import string


class lyricsmirkforce():
    __name__ = 'lyrics.mirkforce'
    __version__ = '0.1'
    __author__ = 'Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = 'API to load lyrics.mirkforce.net lyrics'
    
    URL = ""
    
    
    def get_lyrics( self , artist, song ):
        #artist_name = artist.replace(" ","_")
        #artist_name = artist_name.replace("\'","")
        artist_name = self.prepare(artist, True)
        #artist_name = urllib.quote(artist_name.encode('utf-8'))
        #song_name = song.replace(" ","_")
        #song_name = song_name.replace("\'","")
        #song_name = urllib.quote(song_name.encode('utf-8'))
        song_name = self.prepare(song)
           
        URL = "http://lyrics.mirkforce.net/" + artist_name + "/" + song_name + ".txt"
        print URL
        self.URL = URL
        try:
            web = urllib2.urlopen(URL)
            return web.read()
        except:
            return "No Lyric Found"        
        
    
    #====================== PREPARE ================================#
    def prepare(self, str, artist=False):
        s = str.decode('utf-8')
        s = s.lower()
        if artist:
            s = re.sub('^[Tt][Hh][Ee] ?', '', s)
        s = re.sub('[\[\(](live|bonus|feat|ft).*?[\]|\)]', '', s)
        s = s.encode('utf-8')
        s = s.translate(string.maketrans('',''), string.punctuation + ' -')
        s = urllib.quote(s)
        return s
        
        
    #==================== GET WEBPAGE ============================= #
    def get_webpage(self):
        return self.URL
