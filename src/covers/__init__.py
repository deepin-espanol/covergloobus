import os

from common import ABS_PATH

class GenericCover(object):
    __loaded = False

    __title__ = 'GenericLyric'
    __version__ = '0.0'
    __authors__ = 'Authors'
    __desc__ = 'Description goes here'

    __local__ = False

    @staticmethod
    def load():
        if not GenericCover.__loaded:
            for name in os.listdir(os.path.join(ABS_PATH, 'covers')):
                if name.endswith('.py') and name != '__init__.py':
                    __import__('covers.' + name[:-3])
                GenericCover.__loaded = True
        return GenericCover.__subclasses__()

