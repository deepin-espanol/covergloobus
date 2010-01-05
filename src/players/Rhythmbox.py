#!/usr/bin/env python

# Rythmbox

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
	
    ns = "org.gnome.Rhythmbox"
    DBUS_NAME   = 'org.gnome.Rhythmbox'
    DBUS_OBJECT = '/org/gnome/Rhythmbox/Player'
	
    playerAPI = None
    shellAPI  = None
    
    

    def is_active(self, dbus_iface):		#Is the player open?
        if self.ns in dbus_iface.ListNames(): return True
        else: return False

    def connect(self):
        self.session_bus = dbus.SessionBus()
        proxy_obj1 = self.session_bus.get_object(self.ns, '/org/gnome/Rhythmbox/Player')
        proxy_obj2 = self.session_bus.get_object(self.ns, '/org/gnome/Rhythmbox/Shell')
        self.playerAPI = dbus.Interface(proxy_obj1, self.ns+".Player")
        self.shellAPI = dbus.Interface(proxy_obj2, self.ns+".Shell")
        self.session_bus.add_signal_receiver(self.playing_changed_handler, 
        	"playingChanged", 'org.gnome.Rhythmbox.Player', 
        	'org.gnome.Rhythmbox', '/org/gnome/Rhythmbox/Player')
        	
        self.session_bus.add_signal_receiver(self.song_changed_handler, 
        	"playingUriChanged", 'org.gnome.Rhythmbox.Player', 
        	'org.gnome.Rhythmbox', '/org/gnome/Rhythmbox/Player')
        	
    def disconnect(self):
		self.session_bus.remove_signal_receiver(self.playing_changed_handler, 
        	"playingChanged", 'org.gnome.Rhythmbox.Player', 
        	'org.gnome.Rhythmbox', '/org/gnome/Rhythmbox/Player')
        	
		self.session_bus.remove_signal_receiver(self.song_changed_handler, 
        	"playingUriChanged", 'org.gnome.Rhythmbox.Player', 
        	'org.gnome.Rhythmbox', '/org/gnome/Rhythmbox/Player')
	
    def get_title(self):					#Get Title
        try:
            return self.getProperty('title')
        except:
            return ""
	
    def get_album(self):					#Get Album
        try:
            return self.getProperty('album')
        except:
            return ""
        
    def get_artist(self):					#Get Artist
        try:
            return self.getProperty('artist')
        except:
            return ""
		
    def get_rating(self):					#Get Rating
        try:
            return int(self.getProperty('rating'))
        except:
            return ""

    def get_cover_path(self, path=None):				#Get Cover Path
        try:
            if path == None:
                path = str(self.getProperty('rb:coverArt-uri'))
            path = path[7:]
            path = path.encode('utf-8')
            path = urllib.unquote(path)
            return path
        except:
            return ""
	

    def is_playing(self):					# Returns Boolean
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
            data = self.playerAPI.getPlayingUri()
        message = self.shellAPI.getSongProperties(data)
        self.tr = Track(
            title=message['title'],
            album=message['album'],
            artist=message['artist'],
            rating=message['rating'],
            cover=None)
        try:
            self.tr.cover = message['rb:coverArt-uri']
        except:
            pass
        self.tr.cover = self.get_cover_path(self.tr.cover)
        
        return self.tr
            
	# ============ HANDLERS ==================== #
    def playing_changed_handler(self, message):
        if message:
        	self.state_handler(state='playing')
        else:
        	self.state_handler(state='pause')
        	
    def song_changed_handler(self, message):
        message = self.shellAPI.getSongProperties(message)
        self.tr = Track(
            title=message['title'],
            album=message['album'],
            artist=message['artist'],
            rating=message['rating'],
            cover='')
        gobject.timeout_add(100, self.send_song) #yeah, rhythmbox is tooooo slow to find cover instantly
        
    def send_song(self):
		self.tr.cover = self.get_cover_path()
		self.state_handler(track=self.tr)
		return False
