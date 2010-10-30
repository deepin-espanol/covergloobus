import os

from common import ABS_PATH

class GenericLyric(object):
    _loaded = False

    @staticmethod
    def load():
        if not GenericLyric._loaded:
            for name in os.listdir(os.path.join(ABS_PATH, 'lyrics')):
                if name.endswith('.py') and name != '__init__.py':
                    __import__('lyrics.' + name[:-3])
                GenericLyric.loaded = True
        return GenericLyric.__subclasses__()
