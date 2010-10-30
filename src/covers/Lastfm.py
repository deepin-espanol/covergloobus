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

import cStringIO, gzip, os, urllib2
from xml.dom import minidom
from common import c
from common import _
from covers import GenericCover

class Lastfm(GenericCover):
    __name__ = 'Lastfm'
    __version__ = '0.1'
    __author__ = 'Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = _('Download covers from Last.fm')

    api_key = '03847dec370bfcfe516815d7ff8a3da2'
    info_url = 'http://ws.audioscrobbler.com/2.0/?method=album.getinfo&api_key={api_key}&artist={artist}&album={album}'

    def get_cover(self, artist, album, fd):
        url = self.info_url.format(api_key=self.api_key,
            artist=urllib2.quote(artist),
             album=urllib2.quote(album))
        try:
            request = urllib2.urlopen(url)
            data = request.read()
            xml = minidom.parseString(data)
            xml = xml.getElementsByTagName('lfm')[0]
            if xml.getAttribute('status') != 'ok':
                return None
            album = xml.getElementsByTagName('album')[0]
            url = None
            for image in album.getElementsByTagName('image'):
                if image.getAttribute('size') == 'extralarge':
                    url = image.firstChild.data

            if url:
                request = urllib2.urlopen(url)
                os.write(fd, request.read())
                ext = '.jpg'
                i = url.rfind('.')
                if(i is not -1):
                    ext = url[i+1:]
                return ext

        except:
            c.warning(_('Unable to download cover from Last.fm'))
        return None
