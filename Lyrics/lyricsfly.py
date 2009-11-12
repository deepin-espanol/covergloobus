#!/usr/bin/env python

import urllib
import re
import htmlentitydefs

class lyricsfly():
	__name__ = 'lyricsfly'
	__version__ = '0.1'
	__author__ = 'Jaap Broekhuizen <jaapz.b@gmail.com>'
	__desc__ = 'API to load LyricsFly.com lyrics'
	
	URL = ""
	
	def get_lyrics(self,artist,song):
   		artist_name = artist.replace(" ","%20")
   		artist_name = artist_name.replace("\'","")
		song_name = song.replace(" ","%20")
   		song_name = song_name.replace("\'","")

		self.URL = "http://lyricsfly.com/api/api.php?i=509a8ff86e7a5457b-temporary.API.access&a="+artist_name+"&t="+song_name
		#print self.URL
		web = urllib.urlopen(self.URL)
		webcode = web.read()
		
		try:
			regexp = re.compile ("<tx>(.*)</tx>",re.DOTALL)
			m = re.search(regexp, webcode)
			lyric = m.group(1).replace("[br]", "\n")
		except:
			return "\n No Lyric Found"
		
		lyric = self.unescape(lyric)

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
