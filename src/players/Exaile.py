#!/usr/bin/env python

# Exaile

import os
import dbus
from GenericPlayer import GenericPlayer

class ExailePlayer(GenericPlayer):
    __name__ = 'Exaile'
    __version__ = '0.0'
    __author__ = 'Sterker <s.viilup@gmail.com>'
    __desc__ = 'API to the Exaile Music Player'
    
    ns = "org.exaile.DBusInterface"
    DBUS_NAME   = 'org.exaile.DBusInterface'
    DBUS_OBJECT = '/DBusInterfaceObject'
    
    dbus_object = None;

    def is_active(self, dbus_iface):        #Is the player open?
        if self.ns in dbus_iface.ListNames(): return True
        else: return False

    def connect(self):                        #Connect with dbus
        self.session_bus = dbus.SessionBus()
        self.dbus_object = self.session_bus.get_object(self.DBUS_NAME, self.DBUS_OBJECT)

    def get_title(self):                    #Get Title
    try:            return self.dbus_object.get_title()
    except:    return ""

    def get_album(self):                    #Get Album
    try:            return self.dbus_object.get_album()
    except:    return ""
        
    def get_artist(self):                    #Get Artist
        try:        return self.dbus_object.get_artist()
    except:    return ""

    def get_rating(self):                    #Get Rating
        try:        return self.dbus_object.get_rating()
        except:     return 0
        
    def get_cover_path(self):                    #Get Cover Path and disable Exaile logo when no cover
    #print self.dbus_object.get_cover_path()
    ns=self.dbus_object.get_cover_path()
        if "nocover.png" in ns: return None
    else:  return self.dbus_object.get_cover_path()
        
    def is_playing(self):
    if self.now_playing() == "": return False
    else: return True

    def previous(self, widget, event):
        print "previous"
        self.dbus_object.prev_track()

    def play(self, widget, event):
        print "play or pause"
        self.dbus_object.play_pause()

    def next(self, widget, event):
        print "next"
        self.dbus_object.next_track()
