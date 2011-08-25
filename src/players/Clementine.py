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

import dbus

from common import _
#from generic.Mpris import Mpris
from generic.Mpris2 import Mpris2

# TODO: move to Mpris2 sometime in the future

#class Clementine(Mpris):
class Clementine(Mpris2):

    __title__ = 'Clementine'
    __version__ = '0.3'
    __authors__ = 'Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = _('Clementine music player plugin')

    #DBUS_NAME   = 'org.mpris.clementine'
    DBUS_NAME   = 'org.mpris.MediaPlayer2.clementine'

#    _legacy = False

#    def connect(self):
#        if super(Clementine, self).connect():
#            # clementine before 0.6 had an mpris implementation bug
#            # so we connect to this signals to support those versions
#            # TODO: remove sometime in the future
#            self._signals.append(dbus.SessionBus().add_signal_receiver(
#                self.status_changed, 'StatusChange',
#                'org.freedesktop.MediaPlayer', self.DBUS_NAME, '/TrackList'))
#            self._signals.append(dbus.SessionBus().add_signal_receiver(
#                self.track_changed, 'TrackChange',
#                'org.freedesktop.MediaPlayer', self.DBUS_NAME, '/TrackList'))
#        return self.connected
