#!/usr/bin/env python

import urllib
import re


class absolutelyrics():

    __name__ = 'AbsoluteLyrics'
    __version__ = '0.1.1'
    __author__ = 'BadChoice <guitarboy000@gmail.com>'
    __desc__ = 'API to load AbsoluteLyrics.com lyrics'

    URL = ''
    
    def get_data(self, artsit, song):
        return self.get_lyrics(artist, song)
    
    def get_data( self , artist, song ):
        artist_name = artist.replace(" ","_")
        artist_name = urllib.quote(artist_name.encode('utf-8'))
        song_name = song.replace(" ","_")
        song_name = urllib.quote(song_name.encode('utf-8'))
        URL = "http://absolutelyrics.com/lyrics/view/" + artist_name + "/" + song_name +"/"
        self.URL = URL
        web = urllib.urlopen(URL)
        web_code = web.read()
        
        #print web_code
        
        regexp = re.compile ('<div id="realText">(.*)</p></div>',re.DOTALL)
        m = re.search(regexp, web_code)
        
        #print "===================================\n\n\n"
        #print m
        
        if m:        
            lyric = m.group(1).replace("<br />", "\n")
            #print lyric        
            self.song = unicode.encode(song) +"\n" + unicode.encode(artist) + "\n\n" + lyric
            lyric = re.sub('</?.+?>', '', lyric)
            return lyric
        else:
            return None

    #==================== GET WEBPAGE ============================= #
    def get_webpage(self):
        return self.URL
