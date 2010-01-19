#!/usr/bin/env python

import urllib
import re
import string
import common


class lyricswikia():
    __name__ = 'lyricswikia'
    __version__ = '0.1.2'
    __author__ = 'BadChoice <guitarboy000@gmail.com>'
    __desc__ = 'API to load WikiLyrics.com lyrics'
    
    URL = ""

    def get_data( self , artist, song ):
        artist_name = string.capwords(artist)
        artist_name = artist_name.replace(" ","_")
        artist_name = artist_name.replace("\'","")
        artist_name = urllib.quote(artist_name.encode('utf-8'))
        song_name = string.capwords(song)
        song_name = song_name.replace(" ","_")
        song_name = song_name.replace("\'","")
        song_name = urllib.quote(song_name.encode('utf-8'))
           
        URL = "http://lyrics.wikia.com/" + artist_name + ":" + song_name
        #print URL
        self.URL = URL
        web = urllib.urlopen(URL)
        webcode = web.read()
        
        #print webcode
        #<div class='lyricbox'>                        ==> Lyric start
        #(.*)                                        ==> Lyric itself with some divs
        #(?:<!--(.*?)<p>)                        ==> End of the lyric
        
        regexp = re.compile ("<div class='lyricbox'>(.*)(?:<!--(.*?)<p>)",re.DOTALL)
        m = re.search(regexp, webcode)

        #try:
        if m:
            lyric = m.group(1).replace("<br />", "\n")
            #(?:<div.*>)                 ==> Leading divs
            #(.*)                        ==> Finally the lyric
            regexp = re.compile ("(?:<div.*>)(.*)",re.DOTALL)
            m = re.search(regexp, lyric)
            if m:
                lyric =  m.group(1)

            lyric = common.html_unescape(lyric)
            return lyric
        else:
            #return "       No Lyric Found \n\nAnyway, You can fill it going to the webpage \n\n"
            return None

        
    #==================== GET WEBPAGE ============================= #
    def get_webpage(self):
        return self.URL
