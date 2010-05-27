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
from common import Track
from common import c
from common import _

class Exaile3Player(GenericPlayer):
    """
        Exaile 0.3.x player plugin
    """
    __name__ = 'Exaile3'
    __version__ = '0.1'
    __author__ = 'Rune Svendsen <runesvend@gmail.com>, Jaap Broekhuizen <jaapz.b@gmail.com>, Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = _('Exaile 0.3.x music player plugin')
    
    DBUS_NAME   = 'org.exaile.Exaile'
    DBUS_OBJECT = '/org/exaile/Exaile'
    
    dbus_object = None;

    def is_active(self):
        """
            Initializes class, begins dbus listening if DBUS_NAME is provided
            @param d: dbus.Interface
        """
        if self.DBUS_NAME in self.dbus.ListNames():
            return True
        else:
            return False

    def connect(self):
        """
            Connects player
            @return: boolean, True if successful, False if not
        """
        self.session_bus = dbus.SessionBus()
        self.dbus_object = self.session_bus.get_object(self.DBUS_NAME, 
            self.DBUS_OBJECT)
        if not self.connected:
            # this is for MPRIS plugin:
            #self.session_bus.add_signal_receiver(self.playing_changed_handler, 
            #    "StatusChange", 'org.freedesktop.MediaPlayer', 
            #    self.DBUS_NAME, '/Player')
            #self.session_bus.add_signal_receiver(self.song_changed_handler, 
            #    "TrackChange", 'org.freedesktop.MediaPlayer', 
            #    self.DBUS_NAME, '/Player')
            # and this is for latest changes in Exaile  dbus:
            self.session_bus.add_signal_receiver(self.state_changed_handler, 
                "StateChanged", self.DBUS_NAME,
                self.DBUS_NAME, self.DBUS_OBJECT)
            self.session_bus.add_signal_receiver(self.track_changed_handler, 
                "TrackChanged", self.DBUS_NAME,
                self.DBUS_NAME, self.DBUS_OBJECT)
            self.connected = True
        return True
            
    def disconnect(self):
        """
            Disconnects player
        """
        if self.connected:
            #self.session_bus.remove_signal_receiver(self.playing_changed_handler, 
            #    "StatusChange", 'org.freedesktop.MediaPlayer', 
            #    self.DBUS_NAME, '/Player')
            #self.session_bus.remove_signal_receiver(self.song_changed_handler, 
            #    "TrackChange", 'org.freedesktop.MediaPlayer', 
            #    self.DBUS_NAME, '/Player')
            #self.connected = False
            self.session_bus.remove_signal_receiver(self.playing_changed_handler, 
                "StatusChange", self.DBUS_NAME, 
                self.DBUS_NAME, self.DBUS_OBJECT)
            self.session_bus.remove_signal_receiver(self.song_changed_handler, 
                "TrackChange", self.DBUS_NAME, 
                self.DBUS_NAME, self.DBUS_OBJECT)
            self.connected = False

    def get_title(self):
        """
            @return: string, title of current playing song
        """
        try:
            return self.dbus_object.GetTrackAttr('title')
        except:
            return ""

    def get_album(self):
        """
            @return: string, album name of current playing song
        """
        try:
            return self.dbus_object.GetTrackAttr('album')
        except:
            return ""
        
    def get_artist(self):
        """
            @return: string, artist name of current playing song
        """
        try:
            return self.dbus_object.GetTrackAttr('artist')
        except:
            return ""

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
            return int((float(self.dbus_object.GetTrackAttr('__rating')) * 5) / 100)
        except:
            return 0
        
    def get_cover_path(self, data=None):
        """
            @param data: dictionary, contains info about current playing song.
                optional
            @return: string, path to the album art image of current playing
                songm, (not URI)
        """
        try:
            if data:
                cover = self.search_cover(data['location'],data)
                if cover:
                    return cover
            try:
                cover = str(self.dbus_object.GetCoverData())
            except:
                pass
            if cover:
                cover = urllib.unquote(cover.encode('utf-8'))
                if cover[:7] == "file://":
                    cover = cover[7:]
                return path
        except:
            return ''

    def get_state(self,data=None):
        """
            Returns players actual state.
            @return: string - playing, paused, stopped
        """
        #this is bad, uses MPRIS :(
        #if not data:
        #    data = self.dbus_object.GetStatus()
        #if data[0] == 0:
        #    return 'playing'
        #if data[0] == 1:
        #    return 'paused'
        #if data[0] == 2:
        #    return 'stopped'
        
        #this is good uses core dbus methods
        return str(self.dbus_object.GetState())
        
    def is_playing(self):
        """
            @return: boolean, True if player is playing, False if not
        """
        return self.dbus_object.IsPlaying()

    def previous(self, widget, event):
        """
            Changes song to previous
        """
        if self.active:
            self.dbus_object.Prev()

    def play(self, widget, event):
        """
            Plays or pauses the player
        """
        if self.active:
            self.dbus_object.PlayPause()

    def next(self, widget, event):
        """
            Changes song to next
        """
        if self.active:
            self.dbus_object.Next()
        
    def get_track(self, data=None):
        """
            Prepares a Track object with current playing song data
            
            @param data: dictionary, contains info about current playing song.
                optional
            @return: Track, object with current playing song data
        """
        if not data:
            data = {
                'title' : self.get_title(),
                'album' : self.get_album(),
                'artist': self.get_artist(),
                'rating': self.get_rating(),
                'genre' : self.dbus_object.GetTrackAttr('genre'),
                'tracknumber' : self.dbus_object.GetTrackAttr('tracknumber'),
                'year'  : self.dbus_object.GetTrackAttr('date'),
                'location'    : self.dbus_object.GetTrackAttr('__loc')
            }
        else:
            data['rating'] = self.get_rating()

        #vals = ('title','album','artist', 'genre', 'year', 'tracknumber',
        #    'location', 'rating')
        #for key in [key for key in vals if key not in data]:
        #    c.warning('EXAILE3: '+ key +' not found in current track')
        #    data[key] = ''
        
        track = Track(
            title  = data['title'],
            album  = data['album'],
            artist = data['artist'],
            genre  = data['genre'],
            year   = data['year'],
            rating = data['rating'],
            tracknumber = data['tracknumber'],
            cover  = self.get_cover_path(data)
        )
        return track

    def can_set_rating(self):
        """
            Returns True if players D-Bus interface supports setting rating,
            return False otherwise
        """
        return True

    def set_rating(self,rating):
        if 0 <= rating and rating <= 5:
            rating *= 20.0
            self.dbus_object.SetTrackAttr('__rating', rating)
        
# ================================= HANDLERS ================================= #

    def playing_changed_handler(self, message):
        """
            for MPRIS plugin
            Handles StatusChanged dbus signal, calls state_handler()
            
            @param message: list
        """
        self.state_handler(state=self.get_state(message))
            
    def song_changed_handler(self, message):
        """
            for MPRIS plugin
            Handles TrackChanged dbus signal, calls state_handler()
            
            @param message: dictionary with current playing song stats
        """
        track = self.get_track(message)
        self.state_handler(track=track)

    def state_changed_handler(self):
        """
            Handles StateChanged dbus signal, calls state_handler()
        """
        self.state_handler(state=self.get_state())

    def track_changed_handler(self):
        """
            Handles TrackChanged dbus signal, calls state_handler()
        """
        track = self.get_track()
        self.state_handler(track=track)
