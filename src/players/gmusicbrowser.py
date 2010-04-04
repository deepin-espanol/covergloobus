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
from GenericPlayer import GenericPlayer
from common import Track
from common import c

class gmusicbrowserPlayer(GenericPlayer):
    """
        Audacious 2.x player plugin
        I was NOT tested with Audacious 1.5!
        There is no guarantee it will or won't work with Audacious < 2
    """
    __name__ = 'gmusicbrowser'
    __version__ = '0.1'
    __author__ = 'Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = 'API to the gmusicbrowser'
    
    DBUS_NAME   = 'org.gmusicbrowser'
    DBUS_OBJECT = '/org/gmusicbrowser'
    
    dbus_object = None

    current_id = None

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
        session_bus = dbus.SessionBus()
        self.dbus_object = session_bus.get_object(self.DBUS_NAME, 
            self.DBUS_OBJECT)
        if not self.connected:
            #session_bus.add_signal_receiver(self.playing_changed_handler, 
            #    "StatusChange", 'org.gmusicbrowser', 
            #    self.DBUS_NAME, self.DBUS_OBJECT)
            session_bus.add_signal_receiver(self.song_changed_handler, 
                "SongChanged", 'org.gmusicbrowser', 
                self.DBUS_NAME, self.DBUS_OBJECT)
            self.connected = True
        return True
            
    def disconnect(self):
        """
            Disconnects player
        """
        if self.connected:
            session_bus = dbus.SessionBus()
            #session_bus.remove_signal_receiver(self.playing_changed_handler, 
            #    "StatusChange", 'org.freedesktop.MediaPlayer', 
            #    self.DBUS_NAME, self.DBUS_OBJECT)
            session_bus.remove_signal_receiver(self.song_changed_handler, 
                "SongChanged", 'org.gmusicbrowser', 
                self.DBUS_NAME, self.DBUS_OBJECT)
            self.connected = False

    def get_title(self):
        """
            @return: string, title of current playing song
        """
        try: 
            return self.dbus_object.CurrentSong()['title']
        except:
            return ""

    def get_album(self):
        """
            @return: string, album name of current playing song
        """
        try: 
            return self.dbus_object.CurrentSong()['album']
        except:
            return ""
        
    def get_artist(self):
        """
            @return: string, artist name of current playing song
        """
        try: 
            return self.dbus_object.CurrentSong()['artist']
        except:
            return ""

    def get_rating(self):
        """
            @return: integer, [0-5] value, representing rating of current
                playing song
        """
        try:
            rating = str(self.get_tag('rating'))
            return (int(rating)/20)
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
            if not data:
                data = self.dbus_object.CurrentSong()
            cover = self.search_cover(data['path'], data, False)
            if cover:
                return cover
            if 'album_picture' in data:
                cover = data['album_picture']
                if cover[-4:] in ('.jpg', 'jpeg','.png','.gif'):
                    return cover
        except:
            pass
        return ''

    def get_state(self):
        """
            Returns players actual state.
            @return: string - playing, paused, stopped
        """
        try:
            if self.dbus_object.Playing() is 0:
                return 'playing'
        except:
            pass
        return 'paused'

    def is_playing(self):
        """
            @return: boolean, True if player is playing, False if not
        """
        try:
            if self.dbus_object.Playing() is 0:
                return True
        except:
            pass
        return False

    def previous(self, widget, event):
        """
            Changes song to previous
        """
        if self.active:
            self.dbus_object.RunCommand('PrevSong')

    def play(self, widget, event):
        """
            Plays or pauses the player
        """
        if self.active:
            self.dbus_object.RunCommand('PlayPause')

    def next(self, widget, event):
        """
            Changes song to next
        """
        if self.active:
            self.dbus_object.RunCommand('NextSong')
        
    def get_track(self):
        """
            Prepares a Track object with current playing song data
            
            @param data: dictionary, contains info about current playing song.
                optional
            @return: Track, object with current playing song data
        """

        data = self.dbus_object.CurrentSong()

        vals = ('title','album','artist', 'track',
            'path')
        for key in [key for key in vals if key not in data]:
            c.warning('gmusicbrowser: '+ key +' not found in current track')
            data[key] = ''
        
        track = Track(
            title  = data['title'],
            album  = data['album'],
            artist = data['artist'],
            genre  = self.get_tag('genre'),
            year   = self.get_tag('date'),
            tracknumber = data['track'],
            rating = self.get_rating(),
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
            rating = rating*20;
            self.set_tag('rating',str(rating))
        
# ================================= HANDLERS ================================= #

    #def playing_changed_handler(self, message):
    #    """
    #        Handles StatusChanged dbus signal, calls state_handler()
    #        
    #        @param message: list
    #    """
    #    self.state_handler(state=self.get_state(message))
            
    def song_changed_handler(self, message):
        """
            Handles TrackChanged dbus signal, calls state_handler()
            
            @param message: dictionary with current playing song stats
        """
        try:
            self.current_id = int(message)
        except:
            self.current_id = None
        track = self.get_track()
        self.state_handler(track=track)
        
# ================================= HELPERS ================================== #

    def get_tag(self, name):
        try:
            if self.current_id:
                id = str(self.current_id)
            else:
                data = self.dbus_object.CurrentSong()
                id = data['path'] + '/' + data['file']
            return self.dbus_object.Get((id,name))
        except:
            return ''

    def set_tag(self, name,val):
        try:
            if self.current_id:
                id = str(self.current_id)
            if self.current_id:
                data = self.dbus_object.CurrentSong()
                id = data['path'] + '/' + data['file']
            self.dbus_object.Set((id,name,val))
        except:
            return
