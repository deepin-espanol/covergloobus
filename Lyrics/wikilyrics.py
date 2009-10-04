#!/usr/bin/env python

import urllib
import re


class wikilyrics():
    __name__ = 'WikiLyrics'
    __version__ = '0.1'
    __author__ = 'BadChoice <guitarboy000@gmail.com>'
    __desc__ = 'API to load WikiLyrics.com lyrics'
    
    
    def get_song( self , artist, song ):
    
   		artist_name = artist.replace(" ","_")
		song_name = song.replace(" ","_")
		URL = "http://lyricwiki.org/" + artist_name + ":" + song_name
		print URL
		web = urllib.urlopen(URL)
		web_code = web.read()
		
		regexp = re.compile ("<div class='lyricbox' >(.*)<p>",re.DOTALL)
		m = re.search(regexp, web_code)
		
		
		if m:		
			lyric = m.group(1).replace("<br />", "\n")
			#print lyric		
			self.song = unicode.encode(song) +"\n" + unicode.encode(artist) + "\n\n" + lyric
			return lyric
		else:
			return False
