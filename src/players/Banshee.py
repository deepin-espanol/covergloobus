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
from common import COVER, STATE, TIME, TRACK
from GenericPlayer import GenericPlayer

class BansheePlayer(GenericPlayer):
    """
        Banshee player plugin
    """
    __name__ = 'Banshee'
    __version__ = '0.1'
    __author__ = 'BadChoice <guitarboy000@gmail.com>, Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = _('Banshee music player plugin')

    DBUS_NAME   = 'org.bansheeproject.Banshee'
    DBUS_OBJECT = '/org/bansheeproject/Banshee/PlayerEngine'

    iface = None
    ctrl = None

    state = None

    capabilities = ('rating', 'time', 'seek', 'volume')

    def connect(self):
        """
            Connects player
            @return: boolean, True if successful, False if not
        """
        self.session_bus = dbus.SessionBus()

        obj = self.session_bus.get_object(self.DBUS_NAME, self.DBUS_OBJECT)
        self.iface = dbus.Interface(obj,'org.bansheeproject.Banshee.PlayerEngine')

        obj = self.session_bus.get_object(self.DBUS_NAME, '/org/bansheeproject/Banshee/PlaybackController')
        self.ctrl = dbus.Interface(obj,'org.bansheeproject.Banshee.PlaybackController')

        if not self.connected:
            self.session_bus.add_signal_receiver(self.playing_changed_handler,
                "StateChanged", 'org.bansheeproject.Banshee.PlayerEngine',
                'org.bansheeproject.Banshee',
                '/org/bansheeproject/Banshee/PlayerEngine')

            self.session_bus.add_signal_receiver(self.song_changed_handler,
                "EventChanged", 'org.bansheeproject.Banshee.PlayerEngine',
                'org.bansheeproject.Banshee',
                '/org/bansheeproject/Banshee/PlayerEngine')
            self.connected = True
        return True

    def disconnect(self):
        """
            Disconnects player
        """
        if self.connected:
            self.session_bus.remove_signal_receiver(self.playing_changed_handler,
                "StateChanged", 'org.bansheeproject.Banshee.PlayerEngine',
                'org.bansheeproject.Banshee',
                '/org/bansheeproject/Banshee/PlayerEngine')

            self.session_bus.remove_signal_receiver(self.song_changed_handler,
                "EventChanged", 'org.bansheeproject.Banshee.PlayerEngine',
                'org.bansheeproject.Banshee',
                '/org/bansheeproject/Banshee/PlayerEngine')
            self.connected = False

    def get_cover_path(self, art_id=None):
        """
            @param filename: string, contains path to current playing song.
                optional
            @return: string, path to the album art image of current playing
                song, (not URI)
        """
        try:
            if not art_id:
                art_id = self.iface.GetCurrentTrack()['artwork-id']
            path = "~/.cache/media-art/" + art_id +".jpg"
            path = os.path.expanduser(path)
            if not os.path.exists(path):
                path = "~/.cache/album-art/" + art_id +".jpg"
            path = os.path.expanduser(path)
            if os.path.exists(path):
                return path
        except:
            pass
        return ''

    def get_state(self,state=None):
        if not state:
            try:
                state = self.iface.GetCurrentState()
            except:
                return State.CLOSED
        if state == 'idle' or state == 'stopped':
            return State.STOPPED
        elif state == 'playing':
            return State.PLAYING
        elif state == 'paused':
            return State.PAUSED

    def previous(self):
        """
            Changes song to previous
        """
        if self.active:
            self.ctrl.Previous(True)

    def play(self):
        """
            Plays or pauses the player
        """
        if self.active:
            self.iface.TogglePlaying()

    def next(self):
        """
            Changes song to next
        """
        if self.active:
            self.ctrl.Next(True)

    def get_track(self, data=None):
        """
            Prepares a Track object with current playing song data

            @param data: dictionary, contains info about current playing song.
                optional
            @return: Track, object with current playing song data
        """
        if not data:
            try:
                data = self.iface.GetCurrentTrack()
            except dbus.DBusException:
                if self.is_active():
                    self.connect()
                    data = self.iface.GetCurrentTrack()
                else:
                    self.state_handler(state='quit')
                    return False

        vals = ('name','album','artist', 'genre', 'year','track-number',
            'URI', 'rating', 'artwork-id')
        for key in [key for key in vals if key not in data]:
            c.warning('BANSHEE: '+ key +' not found in current track')
            data[key] = ''

        track = Track(
            title  = data['name'],
            album  = data['album'],
            artist = data['artist'],
            genre  = data['genre'],
            year   = data['year'],
            rating = data['rating'],
            tracknumber = data['track-number'],
            cover  = self.get_cover_path(data['artwork-id']),
            location = urllib.unquote(data['URI'].encode('UTF-8')),
            length = data['length']
        )

        return track

    def get_position(self):
        try:
            return self.iface.GetPosition() / 1000
        except:
            return 0

    def set_position(self, time):
        try:
            self.iface.SetPosition(dbus.UInt32(time*1000))
        except:
            pass

    def get_volume(self):
        try:
            return self.iface.GetVolume()
        except:
            return 0

    def set_volume(self, volume):
        try:
            self.iface.SetVolume(dbus.UInt16(volume))
        except:
            pass

    def set_rating(self,rating):
        if 0 <= rating and rating <= 5:
            self.iface.SetRating(dbus.Byte(rating))

# ================================= HANDLERS ================================= #

    def playing_changed_handler(self, message,b=None,c=None):
        """
            Handles StatusChanged dbus signal, calls state_handler()

            @param message: string
        """
        state=self.get_state(message)
        if state in (State.PLAYING, State.PAUSED):
            self.state = state
        elif self.state == State.PLAYING and state == State.STOPPED:
            return
        self.cg.update(STATE, state)

    def song_changed_handler(self, message,b=None,c=None):
        """
            Handles TrackChanged dbus signal, calls state_handler()

            @param message: string
        """
        if message in ('startofstream', 'trackinfoupdated'):
            self.cg.update(TRACK, self.get_track())
