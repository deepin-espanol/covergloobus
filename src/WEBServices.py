#!/usr/bin/python
import urllib
import re
import os

# ==================== GET ALBUM FROM WIKILYRICS ============================== #
def wikiLyrics_get_album ( artist, title ):

        artist = artist.replace(" ","_")
        title = title.replace(" ","_")
        URL = "http://lyrics.wikia.com/" + artist + ":" + title
        print "Getting Album: " + URL
        web = urllib.urlopen(URL)

        try:
                webcode = web.read()

                #        appears on the album         //First string
                #        (.*?)                        //Match the title the first time (the ? adds a nongreedy search)
                #        \(.*/>                        //What is afeter the title (its non-greedy so it will return the first one)

                regexp = re.compile ("appears on the album (.*?)\(.*/>",re.DOTALL)
                m = re.search(regexp, webcode)
                return m.group(1)
        except:
                return ""

