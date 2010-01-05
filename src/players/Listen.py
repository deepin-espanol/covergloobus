#!/usr/bin/env python

# Listen

import os
import dbus
from GenericPlayer import GenericPlayer

class ListenPlayer(GenericPlayer):
    __name__ = 'Listen'
    __version__ = '0.0'
    __author__ = 'Kamencesc <kamencesc@gmail.com>'
    __desc__ = 'API to the Listen Music Player'
	
    ns = "org.gnome.Listen"
    DBUS_NAME   = 'org.gnome.Listen'
    DBUS_OBJECT = '/org/gnome/listen'
	
    dbus_object = None
    timeout_id = None

    def is_active(self, dbus_iface):		#Is the player open?
        if self.ns in dbus_iface.ListNames(): return True
        else: return False

    def connect(self):						#Connect with dbus
        self.session_bus = dbus.SessionBus()
        self.dbus_object = self.session_bus.get_object(self.DBUS_NAME, self.DBUS_OBJECT)
        self.timeout_id = gobject.timeout_add(1800, self.check_new_song)
        
    def disconnect(self):
        if self.timeout_id:
			gobject.source_remove(self.timeout_id)
			
    def check_new_song(self):
        self.state_handler(track=True)
        return True
	
    def get_title(self):					#Get Title
	#print "title"
	try:        	return self.dbus_object.get_title()
	except:	return ""
	
    def get_album(self):					#Get Album
	#print "album"
	try:        	return self.dbus_object.get_album()
	except:	return ""
        
    def get_artist(self):					#Get Artist
	#print "artist"
        try:		return self.dbus_object.get_artist()
	except:	return ""

    def get_cover_path(self):				#Get Cover Path
	#print "cover path"
        try:		return self.dbus_object.get_cover_path()
	except:	return None
	
    def is_playing(self):					# Returns Boolean
	#print "playing"
    	try: return self.dbus_object.playing()
	except: return ""

    def previous(self, widget, event):
        #print "previous"
        self.dbus_object.previous(True)	

    def play(self, widget, event):
        #print "play or pause"
        self.dbus_object.play_pause()
        
    def next(self, widget, event):
        #print "next"
        self.dbus_object.next()	

