#!/usr/bin/env python

import urllib
import re


class lyricscom():

    __name__ = 'Lyrics.com'
    __version__ = '0.1'
    __author__ = 'BadChoice <guitarboy000@gmail.com>'
    __desc__ = 'API to load Lyrics.com lyrics'
    
    URL = ""
    
    def get_lyrics( self , artist, song ):
    
        artist_name = artist.replace(" ","-")
        artist_name = artist_name.replace("\'","")
        artist_name = urllib.quote(artist_name.encode('utf-8'))
        song_name = song.replace(" ","-")
        song_name = song_name.replace("\'","")
        song_name = urllib.quote(song_name.encode('utf-8'))
        
        URL = "http://lyrics.com/lyrics/" + artist_name + "/" + song_name +".html"
        print URL
        self.URL = URL
        web = urllib.urlopen(URL)
        webcode = web.read()
        
        #the *? is non greedy so it takes just one <div
        #<div id="lyric_space"> ===> Start of the div where the song is located
        #(?:\s*?<.*?>)?                ===> Take out all the leading spaces and one <*>  (Non greedy!!!!)
        #    (?:          ==> don't count it on group
        #    \s*?         ==> leading whitespaces (Non greddy)
        #    <.*?>        ==> the <*> (Non greedy)
        #    )?           ==> one time or zero
               
        #(.*)         ===> The lyric
        #---<br />    ===> Match the end of the lyric

        regexp = re.compile ('<div id="lyric_space">(?:\s*?<.*?>)?(.*)---<br />',re.DOTALL)
        m = re.search(regexp, webcode)

        if m:
            lyric = m.group(1).replace("<br />", "")
            lyric = lyric.replace("&#xD;", "")
            lyric = lyric.strip()
            return lyric
        else:
            return "       No lyric found"
                
    #==================== GET WEBPAGE ============================= #
    def get_webpage(self):
        return self.URL
