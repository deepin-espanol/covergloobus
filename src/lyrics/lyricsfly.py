#!/usr/bin/env python

import urllib2
import re
import htmlentitydefs
from xml.dom import minidom 

class lyricsfly():
	__name__ = 'lyricsfly'
	__version__ = '0.1'
	__author__ = 'Jaap Broekhuizen <jaapz.b@gmail.com>, Jordi Hernandez <guitarboy000@gmail.com>'
	__desc__ = 'API to load LyricsFly.com lyrics'
	
	URL = ""
	
	def get_lyrics(self,artist,song):
   		artist_name = artist.replace(" ","_")
   		artist_name = artist_name.replace("\'","")
		song_name = song.replace(" ","_")
   		song_name = song_name.replace("\'","")

		self.URL = "http://lyricsfly.com/api/api.php?i=b544f8356580eb51f-temporary.API.access&a="+artist_name+"&t="+song_name
		print self.URL
		web = urllib2.urlopen(self.URL) 
		try: 
			xml = minidom.parseString(web.read())
		  	lyric = xml.getElementsByTagName("tx")[0].childNodes[0].nodeValue.replace("[br]","")
		except:
			lyric="Not Found"

		print lyric
		return lyric

	#==================== UNESCAPE UNICODE ========================= #
	def unescape(self,text):
		def fixup(m):
			text = m.group(0)
			if text[:2] == "&#":
				# character reference
				try:
					if text[:3] == "&#x":
						return unichr(int(text[3:-1], 16))
					else:
						return unichr(int(text[2:-1]))
				except ValueError:
					pass
			else:
				# named entity
				try:
					text = unichr(htmlentitydefs.name2codepoint[text[1:-1]])
				except KeyError:
					pass
			return text # leave as is
		m = re.sub("&#?\w+;", fixup, text)
		return unicode.encode(m, "utf-8")

	#==================== GET WEBPAGE ============================= #
	def get_webpage(self):
		return self.URL
