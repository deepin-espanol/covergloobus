#!/usr/bin/env python

import urllib
import re


class guitartabs():

	__name__ = 'GuitarTabs.cc'
	__version__ = '0.1'
	__author__ = 'Jaap Broekhuizen <jaapz.b@gmail.com>'
	__desc__ = 'API to load guitartabs.cc tabs'
	
	#Example URL:http://www.guitartabs.cc/tabs/j/jason_mraz/im_yours_tab.html
	
	def get_tabs(self,artist,song):
   		artist_name = artist.replace(" ","_")
   		artist_name = artist_name.lower()
   		
		song_name = song.replace(" ","_")
		song_name = song_name.lower()
		
		first_letter = artist_name[:1]
		#URL = "http://www.guitartabs.cc/tabs/" + first_letter + "/" + artist_name + "/" + song_name +".html"
		URL = "http://www.guitartabs.cc/tabs/e/eagles/after_the_thrill_is_gone_crd.html"
		print URL
		web = urllib.urlopen(URL)
		web_code = web.read()
		
		regexp = re.compile ('<pre>(.*)</pre>',re.DOTALL)
		tabs = re.search(regexp, web_code)
		
		print web_code
		print "--------"
		
		if tabs:		
			tabs = tabs.group(1)
			print tabs		
			return tabs
		else:
			return "\n No Tabs Found"
		
