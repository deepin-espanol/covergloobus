#!/usr/bin/env python

# Banshee

import os
import dbus
import urllib
from GenericPlayer import GenericPlayer
from common import Track

class BansheePlayer(GenericPlayer):
    __name__ = 'Banshee'
    __version__ = '0.0'
    __author__ = 'BadChoice <guitarboy000@gmail.com>'
    __desc__ = 'API to the Banshee Music Player'
	
    ns = "org.bansheeproject.Banshee"
    DBUS_NAME   = 'org.bansheeproject.Banshee'
    DBUS_OBJECT = '/org/bansheeproject/Banshee/PlayerEngine'
	
    dbus_object = None;

    def is_active(self, dbus_iface):		#Is the player open?
        if self.ns in dbus_iface.ListNames(): return True
        else: return False

    def connect(self):						#Connect with dbus
        self.session_bus = dbus.SessionBus()
        self.dbus_object = self.session_bus.get_object(self.DBUS_NAME, self.DBUS_OBJECT)
	
        self.session_bus.add_signal_receiver(self.playing_changed_handler, 
        	"StateChanged", 'org.bansheeproject.Banshee.PlayerEngine', 
        	'org.bansheeproject.Banshee', '/org/bansheeproject/Banshee/PlayerEngine')
        	
        self.session_bus.add_signal_receiver(self.song_changed_handler, 
        	"EventChanged", 'org.bansheeproject.Banshee.PlayerEngine', 
        	'org.bansheeproject.Banshee', '/org/bansheeproject/Banshee/PlayerEngine')
        	
    def disconnect(self):
		self.session_bus.remove_signal_receiver(self.playing_changed_handler, 
        	"StateChanged", 'org.bansheeproject.Banshee.PlayerEngine', 
        	'org.bansheeproject.Banshee', '/org/bansheeproject/Banshee/PlayerEngine')
        	
		self.session_bus.remove_signal_receiver(self.song_changed_handler, 
        	"EventChanged", 'org.bansheeproject.Banshee.PlayerEngine', 
        	'org.bansheeproject.Banshee', '/org/bansheeproject/Banshee/PlayerEngine')
	
	
    def get_title(self):					#Get Title
	try:        	return self.dbus_object.GetCurrentTrack()['name']
	except:	return ""
	
    def get_album(self):					#Get Album
        #ct = self.dbus_object.GetCurrentTrack()
    	#print ct
	try:        	return self.dbus_object.GetCurrentTrack()['album']
	except:	return ""
        
    def get_artist(self):					#Get Artist
        try:		return self.dbus_object.GetCurrentTrack()['artist']
	except:	return ""
		
    def get_rating(self):					#Get Rating
    	try:        return self.dbus_object.GetCurrentTrack()['rating']
        except:     return 0

    def get_cover_path(self, filename=False):
        try:
            if not filename:
                filename = self.dbus_object.GetCurrentUri()
            filename = filename[7:]
            filename = urllib.unquote(filename.encode('utf-8'))
            dirname = os.path.dirname(filename)
            for base in ('folder', 'cover', 'front', 'Folder', 'Cover', 'Front'):
                filename = os.path.join(dirname, '%s.jpg' % base)
                if os.path.exists(filename):
                    return filename
        except:
            pass
        try:
            path = "~/.cache/album-art/" + self.dbus_object.GetCurrentTrack()['artwork-id']+".jpg"
        except:
            return None
        return os.path.expanduser(path)
	
    def is_playing(self):					# Returns Boolean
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
            data = self.dbus_object.GetCurrentTrack()
        self.tr = Track(
            title = data['name'],
            album = data['album'],
            artist = data['artist'],
            rating = 0,
            cover = self.get_cover_path(data['URI']))
        
        return self.tr
            
	# ============ HANDLERS ==================== #
    def playing_changed_handler(self, a,b=None,c=None):
        self.state_handler(state=str(a))
        	
    def song_changed_handler(self, message,b=None,c=None):
		if message == 'startofstream':
			tr = self.get_track()
			self.state_handler(track=self.tr)
