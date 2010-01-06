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
from common import Track

class Exaile3Player(GenericPlayer):
    __name__ = 'Exaile3'
    __version__ = '0.1'
    __author__ = 'Rune Svendsen <runesvend@gmail.com>, Jaap Broekhuizen <jaapz.b@gmail.com>, Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = 'API to the Exaile Music Player'
    
    DBUS_NAME   = 'org.exaile.Exaile'
    DBUS_OBJECT = '/org/exaile/Exaile'
    
    dbus_object = None;

    def is_active(self,):
        if self.DBUS_NAME in self.dbus.ListNames():
            return True
        else:
            return False

    def connect(self):
        self.session_bus = dbus.SessionBus()
        self.dbus_object = self.session_bus.get_object(self.DBUS_NAME, 
            self.DBUS_OBJECT)
        if not self.connected:
            self.session_bus.add_signal_receiver(self.playing_changed_handler, 
                "StatusChange", 'org.freedesktop.MediaPlayer', 
                self.DBUS_NAME, '/Player')
            self.session_bus.add_signal_receiver(self.song_changed_handler, 
                "TrackChange", 'org.freedesktop.MediaPlayer', 
                self.DBUS_NAME, '/Player')
            self.connected = True
        return True
            
    def disconnect(self):
        if self.connected:
            self.session_bus.remove_signal_receiver(self.playing_changed_handler, 
                "StatusChange", 'org.freedesktop.MediaPlayer', 
                self.DBUS_NAME, '/Player')
            self.session_bus.remove_signal_receiver(self.song_changed_handler, 
                "TrackChange", 'org.freedesktop.MediaPlayer', 
                self.DBUS_NAME, '/Player')
            self.connected = False

    def get_title(self):
        try:
            return self.dbus_object.GetTrackAttr('title')
        except:
            return ""

    def get_album(self):
        try:
            return self.dbus_object.GetTrackAttr('album')
        except:
            return ""
        
    def get_artist(self):
        try:
            return self.dbus_object.GetTrackAttr('artist')
        except:
            return ""

    def get_rating(self):
    #GetTrackAttr('__rating')) returns a string describing the rating in percent.
    #    This string includes a decimal point and a zero following the decimal point,
    #    so 3 out of 5 starts returns "60.0"
    #this code works assuming that the rating that get_rating should return is "number of stars out of 5"
        try:
            return int((float(self.dbus_object.GetTrackAttr('__rating')) * 5) / 100)
        except:
            return 0
        
    def get_cover_path(self, filename=None, data=None):
        if not filename:
		    filename = self.dbus_object.GetTrackAttr('location')
		    print filename
        path = self.search_cover(filename,data)
        if path:
            return path
        
        try:
            path = str(self.dbus_object.GetCoverData())
            if len(path) == 0:
                return ""
            path = urllib.unquote(path.encode('utf-8'))
            if path[:7] == "file://":
                return path[7:]
            else:
                return path
        except:
            return ''
        
    def is_playing(self):
        return self.dbus_object.IsPlaying()

    def previous(self, widget, event):
        print "previous"
        self.dbus_object.Prev()

    def play(self, widget, event):
        print "play or pause"
        self.dbus_object.PlayPause()

    def next(self, widget, event):
        print "next"
        self.dbus_object.Next()
        
    def get_track(self, data=None):
        track = None
        if data:
            track = Track(
                title=data['title'],
                album=data['album'],
                artist=data['artist'],
                rating=self.get_rating(),
                cover=self.get_cover_path(data['location'],data)
            )
        else:
            artist = self.get_artist()
            album = self.get_album()
            location = self.dbus_object.GetTrackAttr('location')
            track = Track(
                title=self.get_title(),
                album=album,
                artist=artist,
                rating=self.get_rating(),
                cover=self.get_cover_path(location, {'artist':artist, 'album':album})
            )
        return track
        
        # ============ HANDLERS ==================== #
    def playing_changed_handler(self, message):
        state = int(message[0])
        if state == 0:
            self.state_handler(state='playing')
        elif state == 1:
            self.state_handler(state='paused')
        elif state == 2:
            self.state_handler(state='stopped')
            
    def song_changed_handler(self, message):
        track = self.get_track(message)
        self.state_handler(track=track)

