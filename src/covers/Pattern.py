import os

from common import _
from covers import GenericCover

class Pattern(GenericCover):
    __title__ = 'Pattern Search'
    __version__ = '0.1'
    __authors__ = 'Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = _('Search cover in filesystem using user defined pattern')

    __local__ = True

    def get_cover(self, track):
        # <album>
        # <artis>
        # <location>
        path = self._pattern

        if path.find('<artist>') > -1:
            path = path.replace('<artist>', track.artist)
        if path.find('<album>') > -1:
            path = path.replace('<album>', track.album)
        if path.find('<location>') > -1:
            path = path.replace('<location>', track.location)

        if os.path.exists(path):
            return path
        return None
