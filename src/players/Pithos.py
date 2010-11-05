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
import os

from common import _
from common import c
from common import State
from common import Track
from common import COVER, STATE, TIME, TRACK
from common import HOME_PATH
from players import GenericPlayer

class Pithos(GenericPlayer):
    __title__ = 'Pithos'
    __version__ = '0.1'
    __authors__ = 'Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = _('Pithos player plugin')

    DBUS_NAME   = 'net.kevinmehall.Pithos'
    DBUS_OBJECT = '/net/kevinmehall/Pithos'

    iface = None

    def connect(self):
        """
            Connects player
            @return: boolean, True if successful, False if not
        """
        session_bus = dbus.SessionBus()
        obj = session_bus.get_object(self.DBUS_NAME, self.DBUS_OBJECT)
        self.iface = dbus.Interface(obj, self.DBUS_NAME)
        if not self.connected:
            session_bus.add_signal_receiver(self.playing_changed_handler,
                "PlayStateChanged", self.DBUS_NAME,
                self.DBUS_NAME, self.DBUS_OBJECT)
            session_bus.add_signal_receiver(self.song_changed_handler,
                "SongChanged", self.DBUS_NAME,
                self.DBUS_NAME, self.DBUS_OBJECT)
            self.connected = True
        return True

    def disconnect(self):
        """
            Disconnects player
        """
        if self.connected:
            session_bus = dbus.SessionBus()
            session_bus.remove_signal_receiver(self.playing_changed_handler,
                "PlayStateChanged", self.DBUS_NAME,
                self.DBUS_NAME, self.DBUS_OBJECT)
            session_bus.remove_signal_receiver(self.song_changed_handler,
                "SongChanged", self.DBUS_NAME,
                self.DBUS_NAME, self.DBUS_OBJECT)
            self.connected = False

    def get_state(self, data=None):
        """
            Returns players actual state.
            @return: string - playing, paused, stopped
        """
        if data is None:
            data = self.iface.IsPlaying()
        if data:
            return State.PLAYING
        else:
            return State.PAUSED

    def get_track(self, data=None):
        """
            Prepares a Track object with current playing song data

            @param data: dictionary, contains info about current playing song.
                optional
            @return: Track, object with current playing song data
        """
        if not data:
            data = self.iface.GetCurrentSong()

        vals = ('title','album','artist')
        for key in [key for key in vals if key not in data]:
            c.warning('%s: %s not found in current track' % ('PITHOS', key))
            data[key] = ''

        track = Track(
            title = data['title'],
            album = data['album'],
            artist= data['artist']
        )
        return track

    def previous(self):
        self.iface.SkipSong()

    def play(self):
        self.iface.PlayPause()

    def next(self):
        self.iface.SkipSong()

# ================================= HANDLERS ================================= #

    def playing_changed_handler(self, message):
        self.cg.update(STATE, self.get_state(message))

    def song_changed_handler(self, message):
        self.cg.update(TRACK, self.get_track(message))
