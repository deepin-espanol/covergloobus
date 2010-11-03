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

import os
import re
import urllib2

from tempfile import NamedTemporaryFile

from common import _
from common import c
from covers import GenericCover

class Amazon(GenericCover):
    __title__ = 'Amazon'
    __version__ = '0.1'
    __authors__ = 'Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = _('Download covers from Amazon.com')

    def get_cover(self, track):
        c.debug("Amazon cover downloader started")

        if not track.artist:
            c.warning(_("No Artist"))
            artist = ''
        else:
            artist = urllib2.quote(track.artist.lower().encode('utf-8'))
        if not track.album:
            c.warning(_("No Album"))
            album = ''
        else:
            album = urllib2.quote(track.album.lower().encode('utf-8'))

        url = "http://www.albumart.org/index.php?srchkey="+artist+"+"+album+"&searchindex=Music"

        c.debug("Amazon url: "+url)

        content = urllib2.urlopen(url).read()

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

        i = path.rfind('.')
        ext = path[i+1:] if i > -1 else '.jpg'
        f = NamedTemporaryFile(delete=False, prefix='cg_tmp_', suffix=ext)

        try:
            f.write(urllib2.urlopen(path).read())
            f.close()
            return f.name
        except:
            c.warning(_('Failed downloading cover'))
            f.close()
            os.unlink(f.name)
        return None
