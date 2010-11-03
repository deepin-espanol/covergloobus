import os

from common import ABS_PATH

class GenericLyric(object):
    __loaded = False

    __title__ = 'GenericLyric'
    __version__ = '0.0'
    __authors__ = 'Authors'
    __desc__ = 'Description goes here'

    @staticmethod
    def load():
        if not GenericLyric.__loaded:
            for name in os.listdir(os.path.join(ABS_PATH, 'lyrics')):
                if name.endswith('.py') and name != '__init__.py':
                    __import__('lyrics.' + name[:-3])
                GenericLyric.__loaded = True
        return GenericLyric.__subclasses__()
