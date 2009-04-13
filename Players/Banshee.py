#!/usr/bin/env python

# Banshee

import os
import dbus
from GenericPlayer import GenericPlayer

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

    def get_cover_path(self):				#Get Cover Path
        #print "Artwork Path:" + self.dbus_object.GetCurrentTrack()['artwork-id']
        #print "File Path: " + os.path.dirname(self.dbus_object.GetCurrentUri()) + "/cover.jpg"
        #dir = os.path.dirname(self.dbus_object.GetCurrentUri())
        #path = dir+ "/cover.jpg"
        #path = path.replace("%20"," ")
        #return path[7:]
        try:		path = "~/.cache/album-art/" + self.dbus_object.GetCurrentTrack()['artwork-id']+".jpg"
	except:	return None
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
