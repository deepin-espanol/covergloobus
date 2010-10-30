import os

from common import ABS_PATH

class GenericCover(object):
    _loaded = False

    @staticmethod
    def load():
        if not GenericCover._loaded:
            for name in os.listdir(os.path.join(ABS_PATH, 'covers')):
                if name.endswith('.py') and name != '__init__.py':
                    __import__('covers.' + name[:-3])
                GenericCover.loaded = True
        return GenericCover.__subclasses__()
