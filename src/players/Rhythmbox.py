#!/usr/bin/env python

# Rythmbox

import os
import dbus
import urllib
from GenericPlayer import GenericPlayer

class RhythmboxPlayer(GenericPlayer):
    __name__ = 'Rhythmbox'
    __version__ = '0.0'
    __author__ = 'BadChoice <guitarboy000@gmail.com>'
    __desc__ = 'API to the Rythmbox Music Player'
	
    ns = "org.gnome.Rhythmbox"
    DBUS_NAME   = 'org.gnome.Rhythmbox'
    DBUS_OBJECT = '/org/gnome/Rhythmbox/Player'
	
    playerAPI = None
    shellAPI  = None


    def is_active(self, dbus_iface):		#Is the player open?
        if self.ns in dbus_iface.ListNames(): return True
        else: return False

    def connect(self):						#Connect with dbus
        self.session_bus = dbus.SessionBus()
        proxy_obj1 = self.session_bus.get_object(self.ns, '/org/gnome/Rhythmbox/Player')
        proxy_obj2 = self.session_bus.get_object(self.ns, '/org/gnome/Rhythmbox/Shell')
        self.playerAPI = dbus.Interface(proxy_obj1, self.ns+".Player")
        self.shellAPI = dbus.Interface(proxy_obj2, self.ns+".Shell")
	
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

    def get_cover_path(self):				#Get Cover Path
        try:
            tmp = str(self.getProperty('rb:coverArt-uri'))
            if tmp[:7] == "file://":
                path = tmp[7:]
                #print tmp[7:]
            else:
                path = tmp[7:]
                #print tmp
	        
            path = self.getProperty('rb:coverArt-uri').encode('utf-8')
            path = urllib.unquote(path).decode('utf-8')
            #print path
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
            #print self.playerAPI.getPlayingUri()
            val = self.shellAPI.getSongProperties(self.playerAPI.getPlayingUri())[name]
            return val
        except:
            return None
