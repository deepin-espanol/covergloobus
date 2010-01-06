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
import gobject

class RhythmboxPlayer(GenericPlayer):
    __name__ = 'Rhythmbox'
    __version__ = '0.1'
    __author__ = 'BadChoice <guitarboy000@gmail.com>, Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = 'API to the Rythmbox Music Player'
    
    DBUS_NAME   = 'org.gnome.Rhythmbox'
    DBUS_OBJECT = '/org/gnome/Rhythmbox/Player'
    playerAPI = None
    shellAPI  = None

    def is_active(self, dbus_iface=None):        #Is the player open?
        if self.DBUS_NAME in self.dbus.ListNames():
            return True
        else:
            return False

    def connect(self):
        self.session_bus = dbus.SessionBus()
        proxy_obj1 = dbus.SessionBus().get_object(self.DBUS_NAME, 
            '/org/gnome/Rhythmbox/Player')
        proxy_obj2 = dbus.SessionBus().get_object(self.DBUS_NAME, 
            '/org/gnome/Rhythmbox/Shell')
        self.playerAPI = dbus.Interface(proxy_obj1, self.DBUS_NAME+".Player")
        self.shellAPI = dbus.Interface(proxy_obj2, self.DBUS_NAME+".Shell")
        if not self.connected:
            dbus.SessionBus().add_signal_receiver(self.playing_changed_handler, 
                "playingChanged", 'org.gnome.Rhythmbox.Player', 
                'org.gnome.Rhythmbox', '/org/gnome/Rhythmbox/Player')
            dbus.SessionBus().add_signal_receiver(self.song_changed_handler, 
                "playingUriChanged", 'org.gnome.Rhythmbox.Player', 
                'org.gnome.Rhythmbox', '/org/gnome/Rhythmbox/Player')
            self.connected = True
        return True
            
    def disconnect(self):
        if self.connected:
            self.session_bus.remove_signal_receiver(self.playing_changed_handler, 
                "playingChanged", 'org.gnome.Rhythmbox.Player', 
                'org.gnome.Rhythmbox', '/org/gnome/Rhythmbox/Player')
            self.session_bus.remove_signal_receiver(self.song_changed_handler, 
                "playingUriChanged", 'org.gnome.Rhythmbox.Player', 
                'org.gnome.Rhythmbox', '/org/gnome/Rhythmbox/Player')
            self.connected = False
    
    def get_title(self):                    #Get Title
        try:
            return self.getProperty('title')
        except:
            return ""
    
    def get_album(self):                    #Get Album
        try:
            return self.getProperty('album')
        except:
            return ""
        
    def get_artist(self):                    #Get Artist
        try:
            return self.getProperty('artist')
        except:
            return ""
        
    def get_rating(self):                    #Get Rating
        try:
            return int(self.getProperty('rating'))
        except:
            return ""

    def get_cover_path(self, path=None, data=None):
        if not path:
            path = self.playerAPI.getPlayingUri()
        cover = ''
        if path:
            cover = self.search_cover(path,data)
        if cover:
            return cover
        elif data:
            filename = os.path.expanduser('~/.cache/rhythmbox/covers/{0} - {1}.jpg'.format(data['artist'],data['album']))
            if os.path.exists(filename):
                return filename
        return '' 

    def is_playing(self):                    # Returns Boolean
        return False

    def previous(self ,widget, event):
        print "Prev"
        self.playerAPI.previous()

    def play(self ,widget, event):
        self.playerAPI.playPause(True)
 

    def next(self ,widget, event):
        print "Next" 
        self.playerAPI.next()
                  
    #PRIVATE METHODS
    def getProperty(self, name):
        try:
            val = self.shellAPI.getSongProperties(self.playerAPI.getPlayingUri())[name]
            return val
        except:
            return None
            
    def get_track(self, data=None):
        if not data:
            try:
                path = self.playerAPI.getPlayingUri()
                data = self.shellAPI.getSongProperties(path)
            except dbus.DBusException:
                if self.is_active():
                    self.connect()
                    path = self.playerAPI.getPlayingUri()
                    data = self.shellAPI.getSongProperties(path)
                else:
                    self.state_handler(state='closed')
                    return
        track = Track(
            title  = data['title'],
            album  = data['album'],
            artist = data['artist'],
            rating = data['rating'],
            genre  = data['genre'],
            cover  = self.get_cover_path(path,data))
        return track
            
    # ============ HANDLERS ==================== #
    def playing_changed_handler(self, message):
        if message:
            self.state_handler(state='playing')
        else:
            self.state_handler(state='paused')
            
    def song_changed_handler(self, message):
        try:
            data = self.shellAPI.getSongProperties(message)
        except dbus.DBusException:
            if self.is_active():
                self.connect()
                data = self.shellAPI.getSongProperties(message)
            else:
                self.state_handler(state='closed')
                return
        self.track = Track(
            title  = data['title'],
            album  = data['album'],
            artist = data['artist'],
            rating = data['rating'],
            genre  = data['genre'],
            cover  = self.get_cover_path(data=data))
        self.state_handler(track=self.track)
