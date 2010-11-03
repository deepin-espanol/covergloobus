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
import urllib

from common import _
from common import c
from common import State
from common import Track
from common import TRACK, STATE
from players import GenericPlayer

class Exaile3Player(GenericPlayer):
    """
        Exaile 0.3.x player plugin
    """
    __title__ = 'Exaile 0.3.x'
    __version__ = '0.1'
    __authors__ = 'Rune Svendsen <runesvend@gmail.com>, Jaap Broekhuizen <jaapz.b@gmail.com>, Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = _('Exaile 0.3.x music player plugin. Requies Exaile 0.3.2 or newer')

    DBUS_NAME   = 'org.exaile.Exaile'
    DBUS_OBJECT = '/org/exaile/Exaile'

    iface = None

    capabilities = ('rating', 'time', 'seek', 'volume')

    def connect(self):
        """Connects player
            @return: boolean, True if successful, False if not
        """
        session_bus = dbus.SessionBus()
        self.iface = session_bus.get_object(self.DBUS_NAME, self.DBUS_OBJECT)
        if not self.connected:
            session_bus.add_signal_receiver(self.state_changed_handler,
                "StateChanged", self.DBUS_NAME, self.DBUS_NAME, self.DBUS_OBJECT)
            session_bus.add_signal_receiver(self.track_changed_handler,
                "TrackChanged", self.DBUS_NAME, self.DBUS_NAME, self.DBUS_OBJECT)
            self.connected = True
        return True

    def disconnect(self):
        """Disconnects player
        """
        if self.connected:
            session_bus = dbus.SessionBus()
            session_bus.remove_signal_receiver(self.state_changed_handler,
                "StatusChange", self.DBUS_NAME, self.DBUS_NAME, self.DBUS_OBJECT)
            session_bus.remove_signal_receiver(self.track_changed_handler,
                "TrackChange", self.DBUS_NAME, self.DBUS_NAME, self.DBUS_OBJECT)
            self.connected = False

    def get_rating(self):
        """
            @return: integer, [0-5] value, representing rating of current
                playing song
        """
        #GetTrackAttr('__rating')) returns a string describing the rating in percent.
        #    This string includes a decimal point and a zero following the decimal point,
        #    so 3 out of 5 starts returns "60.0"
        #this code works assuming that the rating that get_rating should return is "number of stars out of 5"
        try:
            return int((float(self.iface.GetTrackAttr('__rating')) * 5) / 100)
        except:
            return 0

    def get_state(self):
        return State.get(self.iface.GetState())

    def get_track(self):
        data = {
                'title' : self.iface.GetTrackAttr('title'),
                'album' : self.iface.GetTrackAttr('album'),
                'artist': self.iface.GetTrackAttr('artist'),
                'rating': self.get_rating(),
                'genre' : self.iface.GetTrackAttr('genre'),
                'tracknumber' : self.iface.GetTrackAttr('tracknumber'),
                'year' : self.iface.GetTrackAttr('date'),
                'location' : urllib.unquote(self.iface.GetTrackAttr('__loc').encode('utf-8')),
                'rating' : self.get_rating(),
                'length' : int(float(self.iface.GetTrackAttr('__length')))
            }
        return Track(**data)

    def set_rating(self, rating):
        if 0 <= rating and rating <= 5:
            rating *= 20.0
            self.iface.SetTrackAttr('__rating', rating)

    def get_position(self):
        data = str(self.iface.CurrentPosition()).split(':')
        time = 0
        for t in data:
            time = time * 60 + int(t)
        return time

    def set_position(self, time):
        self.iface.Seek(float(time))

    def get_volume(self):
        return int(float(self.iface.GetVolume()))

    def set_volume(self, volume):
        self.iface.ChangeVolume(volume)

    def previous(self):
        """
            Changes song to previous
        """
        if self.active:
            self.iface.Prev()

    def play(self):
        """
            Plays or pauses the player
        """
        if self.active:
            self.iface.PlayPause()

    def next(self):
        """
            Changes song to next
        """
        if self.active:
            self.iface.Next()

# ================================= HANDLERS ================================= #

    def state_changed_handler(self):
        self.cg.update(STATE, self.get_state())

    def track_changed_handler(self):
        self.cg.update(TRACK, self.get_track())
