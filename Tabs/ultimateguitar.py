#!/usr/bin/env python

import urllib
import re
import sys

class ultimateguitar():

	__name__ = 'Ultimate-Guitar.com'
	__version__ = '0.1'
	__author__ = 'Jaap Broekhuizen <jaapz.b@gmail.com>'
	__desc__ = 'API to load Ultimate-Guitar.com tabs'
	
	def get_tabs(self,artist,song):
   		artist_name = artist.replace(" ","_")
   		artist_name = artist_name.lower()
   		
		song_name = song.replace(" ","_")
		song_name = song_name.lower()
		
		first_letter = artist_name[:1]
		#URL = "http://www.guitartabs.cc/tabs/" + first_letter + "/" + artist_name + "/" + song_name +".html"
		URL = "http://www.ultimate-guitar.com/tabs/j/johnny_cash/a_boy_named_sue_crd.htm"
		print URL
		web = urllib.urlopen(URL)
		web_code = web.read()

		regexp = re.compile ("<xmp>(.*)</xmp>",re.DOTALL)
		tabs = re.search(regexp, web_code)

		if tabs:
			print tabs
			return tabs
		else:
			return "\n No tabs found"
