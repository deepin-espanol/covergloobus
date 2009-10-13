#!/usr/bin/env python

# Exaile

import os
import dbus
from GenericPlayer import GenericPlayer

class Exaile3Player(GenericPlayer):
    __name__ = 'Exaile3'
    __version__ = '0.0'
    __author__ = 'Rune Svendsen <runesvend@gmail.com>'
    __desc__ = 'API to the Exaile Music Player'
	
    ns = "org.exaile.Exaile"
    DBUS_NAME   = 'org.exaile.Exaile'
    DBUS_OBJECT = '/org/exaile/Exaile'
	
    dbus_object = None;

    def is_active(self, dbus_iface):		#Is the player open?
        if self.ns in dbus_iface.ListNames(): return True
        else: return False

    def connect(self):						#Connect with dbus
        self.session_bus = dbus.SessionBus()
        self.dbus_object = self.session_bus.get_object(self.DBUS_NAME, self.DBUS_OBJECT)

    def get_title(self):					#Get Title
	try:        	return self.dbus_object.GetTrackAttr('title')
	except:	return ""

    def get_album(self):					#Get Album
	try:        	return self.dbus_object.GetTrackAttr('album')
	except:	return ""
        
    def get_artist(self):					#Get Artist
        try:		return self.dbus_object.GetTrackAttr('artist')
	except:	return ""

    def get_rating(self):					#Get Rating
	#GetTrackAttr('__rating')) returns a string describing the rating in percent.
	#	This string includes a decimal point and a zero following the decimal point,
	#	so 3 out of 5 starts returns "60.0"
	#this code works assuming that the rating that get_rating should return is "number of stars out of 5"
    	try:        return int((float(self.dbus_object.GetTrackAttr('__rating')) * 5) / 100)
        except:     return 0
		
    def get_cover_path(self):					#Get Cover Path and disable Exaile logo when no cover
	##print self.dbus_object.get_cover_path()
	#ns=self.dbus_object.get_cover_path()
        #if "nocover.png" in ns: return None
	#else:  return self.dbus_object.get_cover_path()
	return None #Exaile 0.3.0.1 provides no way of fetching cover path via DBus
		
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
