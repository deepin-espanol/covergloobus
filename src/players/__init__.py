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
import os
import urllib

import common

from common import _
from common import c
from common import State
from common import Track
from common import COVER, STATE, TIME, TRACK
from common import ABS_PATH

def get_players():
    files = os.listdir(os.path.join(ABS_PATH, 'players'))
    players = [f[:-3] for f in files if f.endswith('.py') and f != '__init__.py']
    players.sort(key=str.lower)
    return players

def get_info(name):
    return __import__('players.'+name, fromlist=['players']).__dict__[name].__desc__

def get_class(name):
    return __import__('players.'+name, fromlist=['players']).__dict__[name]

# ============================================================================ #

class GenericPlayer(object):
    """ This class has the basic functions for the player,
        There are some of them that must be implemented for each SpecificPlayer,
        Please, take a look at BansheePlayer.py for an example.
        All Players must extend this class.
    """

    __title__ = 'GenericPlayer'
    __version__ = '0.3'
    __authors__ = 'BadChoice (guitarboy000@gmail.com), Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = 'A Generic API to a Music Player. All Players must extend this'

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

        if self.is_active():
            c.debug("Connecting player")
            self.active = self.connect()

    def is_active(self):
        """ @return: boolean, True if player is running, False if not
        """
        if self.DBUS_NAME in self.cg.dbus_iface.ListNames():
            return True
        else:
            return False

    def _dbus_handler(self, name, a=None, b=None):
        """Callback recieves dbus signal NameOwnerChanged, controls senders
           name and if required calls state_handler with opropriate state.
        """
        if name == self.DBUS_NAME:
            if self.is_active():
                self.active = self.connect()
                if self.active:
                    self.cg.update(STATE, State.STARTED)
            else:
                self.disconnect()
                self.active = False
                self.cg.update(STATE, State.CLOSED)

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
        return self.__title__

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

# ------------------------------ ABSTRACT PART ------------------------------- #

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

    def get_track(self):
        """
            Prepares a Track object with current playing song data

            @param data: dictionary, contains info about current playing song.
                optional
            @return: Track, object with current playing song data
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
        pass

    def set_rating(self, rating):
        pass

    def get_position(self):
        pass

    def set_position(self, time):
        pass

    def get_volume(self):
        pass

    def set_volume(self, volume):
        pass

#=========================== MPRIS PLAYER =====================================#

class MPRISPlayer(GenericPlayer):
    DBUS_OBJECT = '/Player'

    capabilities = ('rating', 'time', 'seek', 'volume')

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
        if not data:
            data = self.iface.GetStatus()
        return data[0] + 1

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
            c.warning('%s: %s not found in current track' % (self.__title__, key))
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
        if self.active:
            self.iface.PositionSet(time*1000)

    def get_volume(self):
        try:
            return self.iface.VolumeGet()
        except:
            return 0

    def set_volume(self, volume):
        if self.active:
            self.iface.VolumeSet(volume)

# --------------------------------- CONTROLS --------------------------------- #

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

# --------------------------------- HANDLERS --------------------------------- #

    def playing_changed_handler(self, message):
        """Handles StatusChanged dbus signal, calls state_handler()

            @param message: list
        """
        self.cg.update(STATE, self.get_state(message))

    def song_changed_handler(self, message):
        """Handles TrackChanged dbus signal, calls state_handler()

            @param message: dictionary with current playing song stats
        """
        self.cg.update(TRACK, self.get_track(message))

# ============================ COMMAND LINE PLAYER =========================== #

class CliPlayer(GenericPlayer):
    COMMAND = None
    OBSERVE_TIMEOUT = 5000
    UPDATE_TIMEOUT = 2000

    _observe_command_id = 0
    _observe_pid_id = 0
    _timeout_id = 0

    _pid = None

    def is_active(self):
        if self.COMMAND:
            self._pid = common.check_command(self.COMMAND)
            if self._pid is not None:
                return True
            else:
                self._observe_command_id = gobject.timeout_add(
                                                        self.OBSERVE_TIMEOUT,
                                                        self._observe_command)
                return False
        else:
            raise Exception('CliPlayer: COMMAND not defined')

    def _observe_command(self):
        self._pid = common.check_command(self.COMMAND)
        if self._pid is not None:
            self.active = self.connect()
            if self.active:
                self.cg.update(STATE, State.STARTED)
                self._observe_pid_id = gobject.timeout_add(
                                                        self.OBSERVE_TIMEOUT,
                                                        self._observe_pid)
                self._observe_command_id = 0
                return False
        return True

    def _observe_pid(self):
        if not os.path.exists(os.path.join('/proc', self._pid)):
            self.disconnect()
            self.cg.update(STATE, State.CLOSED)
            self._observe_command_id = gobject.timeout_add(
                                                        self.OBSERVE_TIMEOUT,
                                                        self._observe_command)
            self._observe_pid_id = 0
            return False
        return True

    def connect(self):
        self._timeout_id = gobject.timeout_add(self.UPDATE_TIMEOUT, self.update)
        self.update()
        return True

    def disconnect(self):
        if self._timeout_id:
            gobject.source_remove(self._timeout_id)
            self._timeout_id = 0

    def update(self):
        raise NotImplementedError
