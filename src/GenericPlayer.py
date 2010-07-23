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

from common import Track
from common import c
from common import _
from common import cg

class GenericPlayer(gobject.GObject):
    """
    This class has the basic functions for the player,
    There are some of them that must be implemented for each SpecificPlayer,
    Please, take a look at BansheePlayer.py for an example.
    All Players must extend this class.
    """
    __gsignals__ = {
        'track-changed' : (gobject.SIGNAL_RUN_LAST,
                           gobject.TYPE_NONE, (gobject.TYPE_PYOBJECT,)),
        'state-changed' : (gobject.SIGNAL_RUN_LAST,
                           gobject.TYPE_NONE, (str,))
    }

    __name__    = 'GenericPlayer'
    __version__  = '0.3'
    __author__   = 'BadChoice (guitarboy000@gmail.com), Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__     = 'A Generic API to a Music Player. All Players must extend this'

    ## This variable will be used to store the name of the playing song
    ## <br><b>It has to be updated in the specificPlayer class </b>
    last_song = ""

    active = False
    connected = False

    # State handler callback, called when player is started, closed,
    # playing, paused or stopped.
    #state_handler = None

    config = None

    # main D-Bus interface object
    dbus = None

    DBUS_NAME = None
    DBUS_OBJECT = None

    capabilities = ()

    _last_cover = None
    _last_dirname = None

    def __init__(self, d=None):
        """
            Initializes class, begins dbus listening if DBUS_NAME is provided
            @param d: dbus.Interface
        """
        super(GenericPlayer, self).__init__()
        if d:
            self.dbus = d
        if self.DBUS_NAME:
            dbus.SessionBus().add_signal_receiver(self._dbus_handler,
                "NameOwnerChanged", 'org.freedesktop.DBus',
                None, '/org/freedesktop/DBus')

    def _dbus_handler(self, name, a=None, b=None):
        """
            Callback recieves dbus signal NameOwnerChanged, controls senders
            name and if required calls state_handler with opropriate state.
        """
        if name == self.DBUS_NAME and self.state_handler:
            if self.is_active():
                self.emit('state-changed', 'started')
                #self.state_handler(state='started')
            else:
                self.emit('state-changed', 'closed')
                #self.state_handler(state='closed')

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

    #def set_handler(self, handler):
    #    """
    #        Sets state_handler callback, called by CoverGloobus class when
    #        new player is loaded.
    #    """
    #    self.state_handler = handler

    def set_config(self, config):
        """
            Sets pointer to current CoverGloobus configuration
        """
        self.config = config

    #def search_cover(self, filename=False, data=False,unquote=True):
    #    """
    #        Generic cover searcher
#
    #        @param filename: string, path of current playing song.
     #       @param data: dictionary, info about current playing song,
     #           should contain 'artist' and 'album' keys.
     #       @param unquote: boolean, True if filename is in percent_encoded
     #           format.
     #   """
     #   if filename:
     #       if filename[:7] == 'file://':
     #           filename = filename[7:]
     #       if unquote:
     #           filename = urllib.unquote(filename.encode('utf-8'))
     ##       dirname = os.path.dirname(filename)
      #      if dirname == self._last_dirname:
      #          return self._last_cover
      #      add = ''
      #      try:
      #          add = '|{0} - {1}'.format(data['artist'], data['album'])
      #      except:
      #          pass
      #      pattern = '^(folder|cover|front|album|albumart{0})\.(jpg|jpeg|png|gif)$'.format(add)
      #      reg = re.compile(pattern, re.I)
     #       for file in os.listdir(dirname):
     #           if reg.match(file):
     #               self._last_cover = dirname + '/' + file
    #                return self._last_cover
    #    if data:
    #        pass
    #    return ''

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
        if self.DBUS_NAME in self.dbus.ListNames():
            return True
        else:
            return False

    def player_connect(self):
        """
            Connects player
            @return: boolean, True if successful, False if not
        """
        raise NotImplementedError

    def player_disconnect(self):
        """
            Disconnects player
        """
        raise NotImplementedError

    #def get_title(self):
    #    """
    #        @return: string, title of current playing song
    #    """
    #    pass

    #def get_album(self):
    #    """
    #        @return: string, album name of current playing song
    #    """
    #    pass

    #def get_artist(self):
    #    """
    #        @return: string, artist name of current playing song
    #    """
    #    pass

    #def get_rating(self):
    #    """
    #        @return: integer, [0-5] value, representing rating of current
    #            playing song
    #    """
    #    return ''

    #def get_cover_path(self):
    #    """
    #        @return: string, path to the album art image of current playing
    #            songm, (not URI)
    #    """
    #    return ''

    def get_state(self):
        """
            Returns players actual state.
            @return: string - playing, paused, stopped
        """
        raise NotImplementedError

    def is_playing(self):
        """
            @return: boolean, True if player is playing, False if not
        """
        raise NotImplementedError

    def previous(self ,widget, event):
        """
            Changes song to previous
        """
        pass

    def play(self ,widget, event):
        """
            Plays or pauses the player
        """
        pass

    def next(self ,widget, event):
        """
            Changes song to next
        """
        pass

    def can_set_rating(self):
        """
            Returns True if players D-Bus interface supports setting rating,
            return False otherwise
        """
        return False

    def set_rating(self, rating):
        pass

    def get_position(self):
        pass

    def set_position(self, time):
        pass

gobject.type_register(GenericPlayer)

#=========================== MPRIS PLAYER =====================================#

class MPRISPlayer(GenericPlayer):
    DBUS_OBJECT = '/Player'

    capabilities = ('rating', 'time', 'seek')

    iface = None

    def player_connect(self):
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

    def player_disconnect(self):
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
        return ('playing', 'paused', 'stopped')[data[0]]

    def is_playing(self):
        """
            @return: boolean, True if player is playing, False if not
        """
        return self.iface.GetStatus()[0] == 0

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

    def previous(self, widget, event):
        """
            Changes song to previous
        """
        if self.active:
            self.iface.Prev()

    def play(self, widget, event):
        """
            Plays or pauses the player
        """
        if self.active:
            self.iface.Pause()

    def next(self, widget, event):
        """
            Changes song to next
        """
        if self.active:
            self.iface.Next()

# ================================= HANDLERS ================================= #

    def playing_changed_handler(self, message):
        """
            Handles StatusChanged dbus signal, calls state_handler()

            @param message: list
        """
        #self.state_handler(state=self.get_state(message))
        self.emit('state-changed', self.get_state(message))

    def song_changed_handler(self, message):
        """
            Handles TrackChanged dbus signal, calls state_handler()

            @param message: dictionary with current playing song stats
        """
        #track = self.get_track(message)
        #self.state_handler(track=track)
        self.emit('track-changed', self.get_track(message))
