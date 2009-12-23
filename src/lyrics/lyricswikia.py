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

		try:
				lyric = m.group(1).replace("<br />", "\n")
				#(?:<div.*>)                 ==> Leading divs
				#(.*)                        ==> Finally the lyric
				regexp = re.compile ("(?:<div.*>)(.*)",re.DOTALL)
				m = re.search(regexp, lyric)
				lyric =  m.group(1)

				lyric = self.replace_webcode(lyric)
				return lyric
		except:
				return "       No Lyric Found \n\nAnyway, You can fill it going to the webpage \n\n"
				
        
	#=================== REPLACE WEB CODE ==================== #
    def replace_webcode(self,string):

        #=== CAPITAL LETTERS ====#
        letters = ['A','B','C','D','E','F','G','H','I','J','K','L','M','N','O','P','Q','R','S','T','U','V','W','X','Y','Z']
        i = 65

        for l in letters:
                code = '&#'+ str(i) +';'
                #print "Replace " + code + " => " + l
                i = i+1
                string = string.replace(code,l)

        letters2 = ['a','b','c','d','e','f','g','h','i','j','k','l','m','n','o','p','q','r','s','t','u','v','w','x','y','z']
        i = 97

        #=== NON CAPITAL LETTERS ====#
        for l in letters2:
                code = '&#'+ str(i) +';'
                #print "Replace " + code + " => " + l
                i = i+1
                string = string.replace(code,l)

        numbers = ['0','1','2','3','4','5','6','7','8','9']
        i = 48
        
        #=== NUMBERS ====#
        for l in numbers:
                code = '&#'+ str(i) +';'
                #print "Replace " + code + " => " + l
                i = i+1
                string = string.replace(code,l)


        #=== SPECIAL CHARACTERS ====#
        string = string.replace("&#32;"," ")
        string = string.replace("&#33;","!")
        string = string.replace("&#39;","\'")
        string = string.replace("&#44;",",") 
        string = string.replace("&#63;","?") 
        string = string.replace("&#34;","\"") 
        string = string.replace("&#45;","-") 
        string = string.replace("&#255;","ÿ") 
        string = string.replace("&#46;",".") 
        string = string.replace("&#243;","ó") 
        
        return string
        
	#==================== GET WEBPAGE ============================= #
    def get_webpage(self):
        return self.URL
