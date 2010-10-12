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
import gobject
import gtk
import os
import urllib
import re

from common import c
from common import _
from common import State
from common import Track

class GenericPlayer(object):
    """
    This class has the basic functions for the player,
    There are some of them that must be implemented for each SpecificPlayer,
    Please, take a look at BansheePlayer.py for an example.
    All Players must extend this class.
    """

    __name__    = 'GenericPlayer'
    __version__  = '0.3'
    __author__   = 'BadChoice (guitarboy000@gmail.com), Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__     = 'A Generic API to a Music Player. All Players must extend this'

    ## This variable will be used to store the name of the playing song
    ## <br><b>It has to be updated in the specificPlayer class </b>
    #last_song = ""

    active = False
    connected = False

    #config = None

    DBUS_NAME = None
    DBUS_OBJECT = None

    capabilities = ()

    cg = None

    def __init__(self, cg):
        """
            Initializes class, begins dbus listening if DBUS_NAME is provided
            @param d: dbus.Interface
        """
        super(GenericPlayer, self).__init__()
        self.cg = cg
        if self.DBUS_NAME:
            dbus.SessionBus().add_signal_receiver(self._dbus_handler,
                "NameOwnerChanged", 'org.freedesktop.DBus',
                None, '/org/freedesktop/DBus')
        self.active = self.is_active()
        if self.active:
            self.connect()

    def _dbus_handler(self, name, a=None, b=None):
        """
            Callback recieves dbus signal NameOwnerChanged, controls senders
            name and if required calls state_handler with opropriate state.
        """
        if name == self.DBUS_NAME:
            if self.is_active():
                self.cg.update(common.STATE, State.STARTED)
                self.active = True
            else:
                self.cg.update(common.STATE, State.CLOSED)
                self.active = False

    def close(self):
        """
            Disconnects player and stops listening dbus for NameOwnerChanged
            signal.
        """
        self.disconnect()
        if self.DBUS_NAME:
            dbus.SessionBus().remove_signal_receiver(self._dbus_handler,
                "NameOwnerChanged", 'org.freedesktop.DBus',
                None, '/org/freedesktop/DBus')

    def get_player_name(self):
        """
            Return players name
        """
        return self.__name__

    def get_player_description(self):
        """
            Return players description
        """
        return self.__desc__

    def get_player_version(self):
        """
            Return players version
        """
        return self.__version__

    def get_player_authors(self):
        """
            Return players authors
        """
        return self.__author__

# ============================== ABSTRACT PART =============================== #

    def get_track(self, data=None):
        """
            Prepares a Track object with current playing song data

            @param data: dictionary, contains info about current playing song.
                optional
            @return: Track, object with current playing song data
        """
        raise NotImplementedError

    def is_active(self):
        """
            @return: boolean, True if player is running, False if not
        """
        if self.DBUS_NAME in self.cg.dbus_iface.ListNames():
            return True
        else:
            return False

    def connect(self):
        """
            Connects player
            @return: boolean, True if successful, False if not
        """
        raise NotImplementedError

    def disconnect(self):
        """
            Disconnects player
        """
        raise NotImplementedError

    def get_state(self):
        """
            Returns players actual state.
            @return: string - playing, paused, stopped
        """
        raise NotImplementedError

    def previous(self):
        """
            Changes song to previous
        """
        pass

    def play(self):
        """
            Plays or pauses the player
        """
        pass

    def next(self):
        """
            Changes song to next
        """
        pass

    def mute(self):
        """
            Changes song to next
        """
        pass

    def set_rating(self, rating):
        pass

    def get_position(self):
        pass

    def set_position(self, time):
        pass

#=========================== MPRIS PLAYER =====================================#

class MPRISPlayer(GenericPlayer):
    DBUS_OBJECT = '/Player'

    capabilities = ('rating', 'time', 'seek')

    iface = None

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
                self.DBUS_NAME, self.DBUS_OBJECT)
            session_bus.add_signal_receiver(self.song_changed_handler,
                "TrackChange", 'org.freedesktop.MediaPlayer',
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
                "StatusChange", 'org.freedesktop.MediaPlayer',
                self.DBUS_NAME, self.DBUS_OBJECT)
            session_bus.remove_signal_receiver(self.song_changed_handler,
                "TrackChange", 'org.freedesktop.MediaPlayer',
                self.DBUS_NAME, self.DBUS_OBJECT)
            self.connected = False

    def get_state(self, data=None):
        """
            Returns players actual state.
            @return: string - playing, paused, stopped
        """
        if not self.active:
            return State.CLOSED
        if not data:
            data = self.iface.GetStatus()
        return data[0]

    def get_track(self, data=None):
        """
            Prepares a Track object with current playing song data

            @param data: dictionary, contains info about current playing song.
                optional
            @return: Track, object with current playing song data
        """
        if not data:
            data = self.iface.GetMetadata()

        vals = ('title','album','artist', 'genre', 'year', 'tracknumber',
            'location', 'arturl')
        for key in [key for key in vals if key not in data]:
            c.warning(self.__name__ + ': '+ key +' not found in current track')
            data[key] = ''

        track = Track(
            title       = data['title'],
            album       = data['album'],
            artist      = data['artist'],
            genre       = data['genre'],
            year        = data['year'],
            tracknumber = data['tracknumber'],
            cover       = urllib.unquote(data['arturl'].encode('utf-8')),
            location    = urllib.unquote(data['location'].encode('utf-8'))
        )
        try:
            track.length = int(data['time'])
        except:
            try:
                track.length = int(data['mtime']) / 1000
            except:
                pass

        if track.cover.startswith('file://'):
            track.cover = track.cover[7:]
        return track

    def get_position(self):
        try:
            return self.iface.PositionGet() / 1000
        except:
            return 0

    def set_position(self, time):
        try:
            self.iface.PositionSet(time*1000)
        except:
            pass

# ================================= CONTROLS ================================= #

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
            self.iface.Pause()

    def next(self):
        """
            Changes song to next
        """
        if self.active:
            self.iface.Next()

# ================================= HANDLERS ================================= #

    def playing_changed_handler(self, message):
        """Handles StatusChanged dbus signal, calls state_handler()

            @param message: list
        """
        self.cg.update(common.STATE, self.get_state(message))

    def song_changed_handler(self, message):
        """Handles TrackChanged dbus signal, calls state_handler()

            @param message: dictionary with current playing song stats
        """
        self.cg.update(common.TRACK, self.get_track(message))
