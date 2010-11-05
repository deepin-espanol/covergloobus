import gtk
import dbus
import dbus.service

from common import config
from common import DBUS_NAME
from common import DBUS_PATH

class DBusWrapper(dbus.service.Object):
    def __init__(self, parent):
        bus_name = dbus.service.BusName(DBUS_NAME, bus=dbus.SessionBus())
        super(DBusWrapper, self).__init__(bus_name, DBUS_PATH)
        #dbus.service.Object.__init__(self, bus_name, DBUS_PATH)
        self._parent = parent

    @dbus.service.method(DBUS_NAME)
    def Init(self):
        """ Reloads CoverGloobus """
        config.load()
        self._parent.init()

    @dbus.service.method(DBUS_NAME, in_signature='u')
    def Resize(self, percent):
        """ Resizes CoverGloobus window """
        self._parent._window.scale(percent)

    @dbus.service.method(DBUS_NAME, in_signature='s')
    def SetTheme(self, path):
        """ Resizes CoverGloobus window """
        self._parent._window.init(path)

    @dbus.service.method(DBUS_NAME, in_signature='ii')
    def Move(self, x, y):
        """ Resizes CoverGloobus window """
        self._parent._window.move(x, y)
