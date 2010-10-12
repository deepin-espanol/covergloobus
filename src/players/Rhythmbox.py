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
from GenericPlayer import GenericPlayer

from common import c
from common import _
from common import State
from common import Track
from common import TRACK, STATE

class RhythmboxPlayer(GenericPlayer):
    """
        Rhythmbox player plugin
    """
    __name__ = 'Rhythmbox'
    __version__ = '0.1'
    __author__ = 'BadChoice <guitarboy000@gmail.com>, Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = _('Rythmbox music player plugin')

    capabilities = ('rating', 'time')

    DBUS_NAME   = 'org.gnome.Rhythmbox'
    DBUS_OBJECT = '/org/gnome/Rhythmbox/Player'
    player = None
    shell  = None
    time = 0

    def connect(self):
        """
            Connects player
            @return: boolean, True if successful, False if not
        """
        proxy_obj1 = dbus.SessionBus().get_object(self.DBUS_NAME,
            '/org/gnome/Rhythmbox/Player')
        proxy_obj2 = dbus.SessionBus().get_object(self.DBUS_NAME,
            '/org/gnome/Rhythmbox/Shell')
        self.player = dbus.Interface(proxy_obj1, self.DBUS_NAME+".Player")
        self.shell = dbus.Interface(proxy_obj2, self.DBUS_NAME+".Shell")
        if self.get_state() in ('playing', 'paused'):
            self.time = self.player.getElapsed()
        else:
            self.time = 0
        if not self.connected:
            dbus.SessionBus().add_signal_receiver(self.playing_changed_handler,
                "playingChanged", 'org.gnome.Rhythmbox.Player',
                'org.gnome.Rhythmbox', '/org/gnome/Rhythmbox/Player')
            dbus.SessionBus().add_signal_receiver(self.song_changed_handler,
                "playingUriChanged", 'org.gnome.Rhythmbox.Player',
                'org.gnome.Rhythmbox', '/org/gnome/Rhythmbox/Player')
            dbus.SessionBus().add_signal_receiver(self.time_changed_handler,
                "elapsedChanged", 'org.gnome.Rhythmbox.Player',
                'org.gnome.Rhythmbox', '/org/gnome/Rhythmbox/Player')
            self.connected = True
        return True

    def disconnect(self):
        """
            Disconnects player
        """
        if self.connected:
            dbus.SessionBus().remove_signal_receiver(self.playing_changed_handler,
                "playingChanged", 'org.gnome.Rhythmbox.Player',
                'org.gnome.Rhythmbox', '/org/gnome/Rhythmbox/Player')
            dbus.SessionBus().remove_signal_receiver(self.song_changed_handler,
                "playingUriChanged", 'org.gnome.Rhythmbox.Player',
                'org.gnome.Rhythmbox', '/org/gnome/Rhythmbox/Player')
            dbus.SessionBus().remove_signal_receiver(self.time_changed_handler,
                "elapsedChanged", 'org.gnome.Rhythmbox.Player',
                'org.gnome.Rhythmbox', '/org/gnome/Rhythmbox/Player')
            self.connected = False

    def get_cover_path(self, data):
        """
            @param data: dictionary, contains info about current playing song.
                optional
            @return: string, path to the album art image of current playing
                songm, (not URI)
        """
        try:
            filename = os.path.expanduser('~/.cache/rhythmbox/covers/{0} - {1}.jpg'.format(data['artist'],data['album']))
            if os.path.exists(filename):
                return filename
        except:
            pass
        return ''

    def get_state(self):
        """
            Returns players actual state.
            @return: string - playing, paused, stopped
        """
        if not self.active:
            return State.CLOSED
        if self.player.getPlaying():
            return State.PLAYING
        else:
            if self.player.getPlayingUri() == '':
                return State.STOPPED
            else:
                return State.PAUSED

    def previous(self):
        """
            Changes song to previous
        """
        if self.active:
            self.player.previous()

    def play(self):
        """
            Plays or pauses the player
        """
        if self.active:
            self.player.playPause(True)


    def next(self):
        """
            Changes song to next
        """
        if self.active:
            self.player.next()

    def getProperty(self, name):
        try:
            val = self.shell.getSongProperties(self.player.getPlayingUri())[name]
            return val
        except:
            return None

    def get_track(self, data=None):
        """
            Prepares a Track object with current playing song data

            @param data: dictionary, contains info about current playing song.
                optional
            @return: Track, object with current playing song data
        """
        if not data:
            try:
                path = self.player.getPlayingUri()
                data = self.shell.getSongProperties(path)
            except dbus.DBusException:
                if self.is_active():
                    self.connect()
                    path = self.player.getPlayingUri()
                    data = self.shell.getSongProperties(path)
                else:
                    #self.state_handler(state='closed')
                    cg.emit('state-changed', 'closed')
                    return

        vals = ('title','album','artist', 'genre', 'year', 'track-number',
            'location', 'genre')
        for key in [key for key in vals if key not in data]:
            c.warning('RHYTHMBOX: '+ key +' not found in current track')
            data[key] = ''

        track = Track(
            title  = data['title'],
            album  = data['album'],
            artist = data['artist'],
            rating = data['rating'],
            genre  = data['genre'],
            year   = data['year'],
            tracknumber = data['track-number'],
            location    = urllib.unquote(data['location'].encode('utf-8')),
            cover       = self.get_cover_path(data),
            length = data['duration'])
        return track

    def set_rating(self,rating):
        if 0 <= rating and rating <= 5:
            self.shell.setSongProperty(self.player.getPlayingUri(),
                "rating", dbus.Double(float(rating)))

    def get_position(self):
        return self.time

    def set_position(self, time):
        self.player.setElapsed(time)

# ================================= HANDLERS ================================= #

    def playing_changed_handler(self, message):
        if message:
            self.cg.update(STATE, State.PLAYING)
        else:
            self.cg.update(STATE, State.PAUSED)

    def song_changed_handler(self, message):
        self.cg.update(TRACK, self.get_track())

    def time_changed_handler(self, time):
        self.time = int(time)
