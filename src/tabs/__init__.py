import os

from common import ABS_PATH

class GenericTab(object):
    __loaded = False

    __title__ = 'GenericTab'
    __version__ = '0.0'
    __authors__ = 'Authors'
    __desc__ = 'Description goes here'

    @staticmethod
    def load():
        if not GenericTab.__loaded:
            for name in os.listdir(os.path.join(ABS_PATH, 'tabs')):
                if name.endswith('.py') and name != '__init__.py':
                    __import__('tabs.' + name[:-3])
                GenericTab.__loaded = True
        return GenericTab.__subclasses__()
