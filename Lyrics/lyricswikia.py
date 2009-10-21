#!/usr/bin/env python

import urllib
import re


class lyricswikia():
    __name__ = 'lyricswikia'
    __version__ = '0.1'
    __author__ = 'BadChoice <guitarboy000@gmail.com>'
    __desc__ = 'API to load WikiLyrics.com lyrics'
    
    URL = ""
    
    
    def get_lyrics( self , artist, song ):
    
   		artist_name = artist.replace(" ","_")
   		artist_name = artist_name.replace("\'","")
		song_name = song.replace(" ","_")
   		song_name = song_name.replace("\'","")
   		
		URL = "http://lyrics.wikia.com/" + artist_name + ":" + song_name
		print URL
		self.URL = URL
		web = urllib.urlopen(URL)
		webcode = web.read()
		
		 #print webcode
        #<div class='lyricbox'>                        ==> Lyric start
        #(.*)                                        ==> Lyric itself with some divs
        #(?:<!--(.*?)<p>)                        ==> End of the lyric
        
		regexp = re.compile ("<div class='lyricbox'>(.*)(?:<!--(.*?)<p>)",re.DOTALL)
		m = re.search(regexp, webcode)

		if m:
				lyric = m.group(1).replace("<br />", "\n")
				#(?:<div.*>)                 ==> Leading divs
				#(.*)                        ==> Finally the lyric
				regexp = re.compile ("(?:<div.*>)(.*)",re.DOTALL)
				m = re.search(regexp, lyric)
				lyric =  m.group(1)

				return lyric
		else:
				return "       No Lyric Found"
				
	#==================== GET WEBPAGE ============================= #
    def get_webpage(self):
        return self.URL
