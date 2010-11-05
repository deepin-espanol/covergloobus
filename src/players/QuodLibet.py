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
import subprocess

from common import _
from common import c
from common import State
from common import Track
from common import TRACK, STATE
from players import GenericPlayer

class QuodLibetPlayer(GenericPlayer):
    """
        QuodLibet player plugin
    """
    __title__ = 'QuodLibet'
    __version__ = '0.1'
    __authors__ = 'Daniel Ribeiro <danielrmt@gmail.com>, Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = _('QuodLibet music player plugin')

    DBUS_NAME   = 'net.sacredchao.QuodLibet'
    DBUS_OBJECT = '/net/sacredchao/QuodLibet'

    iface = None

    capabilities = ('rating', 'time')

    def connect(self):
        """
            Connects player
            @return: boolean, True if successful, False if not
        """
        if not self.connected:
            obj = dbus.SessionBus().get_object(self.DBUS_NAME, self.DBUS_OBJECT)
            self.iface = dbus.Interface(obj, self.DBUS_NAME)
            dbus.SessionBus().add_signal_receiver(self.playing_handler,
                "Unpaused", self.DBUS_NAME,
                self.DBUS_NAME, self.DBUS_OBJECT)
            dbus.SessionBus().add_signal_receiver(self.paused_handler,
                "Paused", self.DBUS_NAME,
                self.DBUS_NAME, self.DBUS_OBJECT)
            dbus.SessionBus().add_signal_receiver(self.song_changed_handler,
                "SongStarted", self.DBUS_NAME,
                self.DBUS_NAME, self.DBUS_OBJECT)
            self.connected = True
        return True

    def disconnect(self):
        """
            Disconnects player
        """
        if self.connected:
            self.iface = None
            dbus.SessionBus().remove_signal_receiver(self.playing_handler,
                "Unpaused", self.DBUS_NAME,
                self.DBUS_NAME, self.DBUS_OBJECT)
            dbus.SessionBus().remove_signal_receiver(self.paused_handler,
                "Paused", self.DBUS_NAME,
                self.DBUS_NAME, self.DBUS_OBJECT)
            dbus.SessionBus().remove_signal_receiver(self.song_changed_handler,
                "SongStarted", self.DBUS_NAME,
                self.DBUS_NAME, self.DBUS_OBJECT)
            self.connected = False

    def get_rating(self):
        """
            @return: integer, [0-5] value, representing rating of current
                playing song
        """
        try:
            rating = float(self.iface.CurrentSong()['~#rating'])
            return round( 5.0 * rating )
        except:
            return 0

    def get_state(self):
        """
            Returns players actual state.
            @return: string - playing, paused, stopped
        """
        if self.iface.IsPlaying():
            return State.PLAYING
        else:
            try:
                self.iface.CurrentSong()
                return State.PAUSED
            except:
                return State.STOPPED

    def get_track(self, data=None):
        """
            Prepares a Track object with current playing song data

            @param data: dictionary, contains info about current playing song.
                optional
            @return: Track, object with current playing song data
        """
        if not data:
            data = self.iface.CurrentSong()

        vals = ('title','album','artist', 'genre', 'date', 'tracknumber',
                '~#rating', '~#length')
        for key in [key for key in vals if key not in data]:
            c.warning('%s: %s not found in current track' % ('QUODLIBET', key))
            data[key] = ''

        track = Track(
            title = data['title'],
            album = data['album'],
            artist= data['artist'],
            rating= round(5*float(data['~#rating'])),
            genre = data['genre'],
            year  = data['date'],
            tracknumber = data['tracknumber'],
            location = self.getProperty('~filename'),
            length = data['~#length']
        )
        return track

    def previous(self):
        """
            Changes song to previous
        """
        self.iface.Previous()

    def play(self):
        """
            Plays or pauses the player
        """
        self.iface.PlayPause()


    def next(self ,widget, event):
        """
            Changes song to next
        """
        self.iface.Next()

    def set_rating(self, rating):
        try:
            if 0 <= rating and rating <= 5:
                rating = str( rating / 5.0 )
                if self.active:
                    os.system('quodlibet --set-rating ' + rating)
        except:
            pass

# ============================== PRIVATE METHODS ============================= #

    def getProperty(self, name):
        """
            Get playing music property
        """
        try:
            return self.systemOutput('quodlibet --print-playing "<%s>"' % name)
        except:
            return ''

    def systemOutput(self, command):
        """
            Get output from subprocess
        """
        process = subprocess.Popen(command, stdout=subprocess.PIPE, shell=True)
        os.waitpid(process.pid, 0)
        return process.stdout.read().strip()

# ================================= HANDLERS ================================= #

    def playing_handler(self):
        """
            Handles Unpaused dbus signal, calls state_handler()
        """
        self.cg.update(STATE, State.PLAYING)

    def paused_handler(self):
        """
            Handles Paused dbus signal, calls state_handler()
        """
        self.cg.update(STATE, State.PAUSED)

    def song_changed_handler(self, message):
        """
            Handles TrackChanged dbus signal, calls state_handler()

            @param message: dictionary with current playing song stats
        """
        self.cg.update(TRACK, self.get_track(message))
