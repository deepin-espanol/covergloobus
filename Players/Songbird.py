#!/usr/bin/env python

# Songbird

import os
import dbus
from GenericPlayer import GenericPlayer

class SongbirdPlayer(GenericPlayer):
    __name__ = 'Sonbgird'
    __version__ = '0.0'
    __author__ 	= 'BadChoice <guitarboy000@gmail.com>'
    __desc__ 	= 'API to the Songbird Music Player'
	
    ns = "org.mozilla.songbird"
    DBUS_NAME   = 'org.mozilla.songbird'
    DBUS_OBJECT = '/org/mozilla/songbird'
	
    dbus_object = None;

		
    def is_active(self, dbus_iface):		#Is the player open?
        if self.ns in dbus_iface.ListNames(): return True
        else: return False

    def connect(self):						#Connect with dbus
        self.session_bus = dbus.SessionBus()
        self.dbus_object = self.session_bus.get_object(self.DBUS_NAME, self.DBUS_OBJECT)
	
    def get_title(self):					#Get Title
        return self.dbus_object.getTitle()
	
    def get_album(self):					#Get Album
        return self.dbus_object.getAlbum()

    def get_artist(self):					#Get Artist
        return self.dbus_object.getArtist()
		
    def get_rating(self):					#Get Rating
        return 0

    def get_cover_path(self):				#Get Cover Path
        return ""
	
    def is_playing(self):					# Returns Boolean
        if self.dbus_object.getStatus() == "Playing":
            return True
        else:
            return False
        
