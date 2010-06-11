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
import dbus
from GenericPlayer import MPRISPlayer
from common import c
from common import _

class ClementinePlayer(MPRISPlayer):
    """
        Clementine player plugin
    """
    __name__ = 'Clementine'
    __version__ = '0.1'
    __author__ = 'Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = _('Clementine music player plugin')

    DBUS_NAME   = 'org.mpris.clementine'

    def connect(self):
        """
            Connects player
            @return: boolean, True if successful, False if not
        """
        session_bus = dbus.SessionBus()
        obj = session_bus.get_object(self.DBUS_NAME, self.DBUS_OBJECT)
        self.iface = dbus.Interface(obj,'org.freedesktop.MediaPlayer')
        if not self.connected:
            session_bus.add_signal_receiver(self.playing_changed_handler,
                "StatusChange", 'org.freedesktop.MediaPlayer',
                self.DBUS_NAME, '/TrackList')
            session_bus.add_signal_receiver(self.song_changed_handler,
                "TrackChange", 'org.freedesktop.MediaPlayer',
                self.DBUS_NAME, '/TrackList')
            self.connected = True
        return True

    def disconnect(self):
        """
            Disconnects player
        """
        if self.connected:
            session_bus = dbus.SessionBus()
            session_bus.remove_signal_receiver(self.playing_changed_handler,
                "StatusChange", 'org.freedesktop.MediaPlayer',
                self.DBUS_NAME, self.DBUS_OBJECT)
            session_bus.remove_signal_receiver(self.song_changed_handler,
                "TrackChange", 'org.freedesktop.MediaPlayer',
                self.DBUS_NAME, '/TrackList')
            self.connected = False
