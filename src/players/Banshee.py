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

class BansheePlayer(GenericPlayer):
    __name__ = 'Banshee'
    __version__ = '0.1'
    __author__ = 'BadChoice <guitarboy000@gmail.com>, Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = 'API to the Banshee Music Player'
    
    DBUS_NAME   = 'org.bansheeproject.Banshee'
    DBUS_OBJECT = '/org/bansheeproject/Banshee/PlayerEngine'
    
    dbus_object = None;

    def is_active(self, dbus_iface=None):        #Is the player open?
        if self.ns in self.dbus.ListNames():
            return True
        else:
            return False

    def connect(self):                        #Connect with dbus
        self.session_bus = dbus.SessionBus()
        self.dbus_object = self.session_bus.get_object(self.DBUS_NAME, 
            self.DBUS_OBJECT)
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
            
    def disconnect(self):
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
    
    
    def get_title(self):                    #Get Title
    try:            return self.dbus_object.GetCurrentTrack()['name']
    except:    return ""
    
    def get_album(self):                    #Get Album
        #ct = self.dbus_object.GetCurrentTrack()
        #print ct
    try:            return self.dbus_object.GetCurrentTrack()['album']
    except:    return ""
        
    def get_artist(self):                    #Get Artist
        try:        return self.dbus_object.GetCurrentTrack()['artist']
    except:    return ""
        
    def get_rating(self):                    #Get Rating
        try:        return self.dbus_object.GetCurrentTrack()['rating']
        except:     return 0

    def get_cover_path(self, filename=False):
        try:
            if not filename:
                filename = self.dbus_object.GetCurrentUri()
            filename = self.search_cover(filename)
            if filename:
				return filename
			else:
				path = "~/.cache/album-art/" + self.dbus_object.GetCurrentTrack()['artwork-id']+".jpg"
            	return os.path.expanduser(path)
        except:
            return ''
        
    
    def is_playing(self):                    # Returns Boolean
        #print self.dbus_object.GetCurrentTrack()
        if self.dbus_object.GetCurrentTrack()["CurrentStatus"] == "Playing":
            return True
        else:
            return False
    
    def previous(self, widget, event):
        print "previous"
        dbus_obj = self.session_bus.get_object(self.DBUS_NAME, '/org/bansheeproject/Banshee/PlaybackController')
        dbus_obj.Previous(True)    

    def play(self, widget, event):
        print "play or pause"
        self.dbus_object.TogglePlaying()
        
    def next(self, widget, event):
        dbus_obj = self.session_bus.get_object(self.DBUS_NAME, '/org/bansheeproject/Banshee/PlaybackController')
        dbus_obj.Next(True)    
        print "next"    

    def get_track(self, data=None):
        if not data:
            try:
                data = self.dbus_object.GetCurrentTrack()
            except dbus.DBusException:
                if self.is_active():
                    self.connect()
                    data = self.dbus_object.GetCurrentTrack()
                else:
                    self.state_handler(state='quit')
                    return False
        track = Track(
            title  = data['name'],
            album  = data['album'],
            artist = data['artist'],
            rating = 0,
            cover  = self.get_cover_path(data['URI']),
            genre  = data['genre'])
        
        return track
            
    # ============ HANDLERS ==================== #
    def playing_changed_handler(self, a,b=None,c=None):
        self.state_handler(state=str(a))
            
    def song_changed_handler(self, message,b=None,c=None):
        if message == 'startofstream':
            track = self.get_track()
            self.state_handler(track=track)
