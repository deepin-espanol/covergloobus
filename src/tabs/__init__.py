import os

from common import ABS_PATH

class GenericTab(object):
    _loaded = False

    @staticmethod
    def load():
        if not GenericTab._loaded:
            for name in os.listdir(os.path.join(ABS_PATH, 'tabs')):
                if name.endswith('.py') and name != '__init__.py':
                    __import__('tabs.' + name[:-3])
                GenericTab.loaded = True
        return GenericTab.__subclasses__()
