# Copyright (C) 2009-2010 Gloobus Developers
#
#This program is free software; you can redistribute it and/or
#modify it under the terms of the GNU General Public License
#as published by the Free Software Foundation; either version 2
#of the License, or (at your option) any later version.
#
#This program is distributed in the hope that it will be useful,
#but WITHOUT ANY WARRANTY; without even the implied warranty of
#MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#GNU General Public License for more details.
#
#You should have received a copy of the GNU General Public License
#along with this program; if not, write to the Free Software
#Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301, USA.

import urllib, urllib2
import re
import os
from common import c
from common import _

class AmazonSearch:
	__name__ = 'Amazon'
	__version__ = '0.1'
	__author__ = 'Alexandr Grigorcea <cahr.gr000@gmail.com>'
	__desc__ = _('Download covers from Amazon.com')

	def get_cover(self, artist, album, fd):
		c.debug("Amazon cover downloader started") 
		
		if not isinstance(artist, basestring) or not isinstance(album, basestring):
			return None
	
		if artist == None:
			c.warning(_("No Artist"))
		else:
			artist = urllib.quote(artist.lower().encode('utf-8'))
		if album == None:
			c.warning(_("No Album"))
		else:
			album = urllib.quote(album.lower().encode('utf-8'))

		# check connection
		checkurl = "http://www.google.com/robots.txt"
		try:
			connection = urllib.urlopen(checkurl)
			# succesfull, close connection
			connection.close()
		except:
			# no internets!!! go return nothing
			c.warning(_("No internet connection"))
			return None
	
		url = "http://www.albumart.org/index.php?srchkey="+artist+"+"+album+"&searchindex=Music"

		c.debug("Amazon url: "+url)
	
		web = urllib.urlopen(url)
		content = web.read()

		regex = re.compile("<img src=\"(.*)\" border=\"0\" class=\"image_border\"")
	
		search = re.search(regex, content)
		if search is None:
			c.warning(_("Cover not found on Amazon"))
			return None
		else:
			path = search.group(1)
			c.debug("Image url: "+path)

		# try to find bigger cover
		if path.find('._SL160_') != -1:
			path = path.replace('._SL160_','')
	
		# actually download it
		#try:
			#urllib.urlretrieve(path, temp_path)
		try:
			f = urllib2.urlopen(path)
			os.write(fd, f.read())
		except:
			c.warning(_('Failed downloading cover'))

		ext = '.jpg'
		i = path.rfind('.')
		if(i is not -1):
			ext = path[i+1:]
		
		return ext
