#!/usr/bin/env python

import urllib
import re


class lyricscom():

    __name__ = 'Lyrics.com'
    __version__ = '0.1'
    __author__ = 'BadChoice <guitarboy000@gmail.com>'
    __desc__ = 'API to load Lyrics.com lyrics'
    
    
    def get_song( self , artist, song ):
    
   		artist_name = artist.replace(" ","-")
		song_name = song.replace(" ","-")
		
		URL = "http://lyrics.com/lyrics/" + artist_name + "/" + song_name +".html"
		print URL
		web = urllib.urlopen(URL)
		web_code = web.read()
		
		#print web_code
		
		regexp = re.compile ('<div id="lyric_space">(.*)---',re.DOTALL)
		m = re.search(regexp, web_code)
		
		#print "===================================\n\n\n"
		#print m
		
		if m:		
			lyric = m.group(1).replace("<br />", "")
			lyric = lyric.replace("&#xD;", "")
			#print lyric		
			self.song = unicode.encode(song) +"\n" + unicode.encode(artist) + "\n\n" + lyric
			return lyric
		else:
			return False
