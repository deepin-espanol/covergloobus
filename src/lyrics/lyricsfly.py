#!/usr/bin/env python

import urllib
import urllib2
import re
import lyrics
from xml.dom import minidom 

class lyricsfly():
    __name__ = 'lyricsfly'
    __version__ = '0.1.1'
    __author__ = 'Jaap Broekhuizen <jaapz.b@gmail.com>, Jordi Hernandez <guitarboy000@gmail.com>'
    __desc__ = 'API to load LyricsFly.com lyrics'
    
    URL = ""
    key = '1c0736f65ac693cbd-temporary.API.access'
    #we need a pemanent api key
    
    def get_lyrics(self,artist,song):
        artist_name = artist.replace(" ","_")
        artist_name = artist_name.replace("\'","")
        artist_name = urllib.quote(artist_name.encode('utf-8'))
        song_name = song.replace(" ","_")
        song_name = song_name.replace("\'","")
        song_name = urllib.quote(song_name.encode('utf-8'))

        self.URL = "http://lyricsfly.com/api/api.php?i="+self.key+"&a="+artist_name+"&t="+song_name
        print self.URL
        web = urllib2.urlopen(self.URL) 
        try: 
            xml = minidom.parseString(web.read())
            lyric = xml.getElementsByTagName("tx")[0].childNodes[0].nodeValue.replace("[br]","")
        except:
            lyric = None

        #print lyric
        return lyric

    #==================== GET WEBPAGE ============================= #
    def get_webpage(self):
        return 'http://lyricsfly.com/'
