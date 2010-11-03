import os
import re

from common import _
from covers import GenericCover

PATTERN = '^(folder|cover|front|album|albumart|{0} - {1})\.(jpg|jpeg|png|gif)$'
SHORT_PATTERN = '^(folder|cover|front|album|albumart)\.(jpg|jpeg|png|gif)$'

class Location(GenericCover):
    __title__ = 'Location Search'
    __version__ = '0.1'
    __authors__ = 'Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = _('Search cover in songs directory')

    __local__ = True

    def get_cover(self, track):
        if track.location:
            path = track.location
            if path.startswith('file://'):
                path = path[7:]
            path = os.path.dirname(path)
            if track.artist and track.album:
                pattern = PATTERN.format(re.escape(track.artist),
                                         re.escape(track.album))
            else:
                pattern = SHORT_PATTERN
            reg = re.compile(pattern, re.I)
            for name in os.listdir(path):
                if reg.match(name):
                    return path + '/' + name
        return None
