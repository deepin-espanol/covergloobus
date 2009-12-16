#!/usr/bin/python -OO
# Spotify Plugin
# From spotify-notify by SveinT (sveint@gmail.com)
# Original code by noalwin (lambda512@gmail.com)
# Based on pypanel code
# Developed by BadChoice (jordi.hernandezp@gmail.com)

import os, time, sys, datetime, string
import urllib2
import re
from xml.dom import minidom 
from GenericPlayer import GenericPlayer


try:
	from Xlib import X, display, error, Xatom
	import Xlib.protocol.event
except:
	print "You need the xlib-library. If you are using Ubuntu, try running\n\"sudo apt-get install python-xlib\""
	sys.exit(1)

CURRENT_DIR = os.path.abspath(os.curdir).replace(';','')+"/"


class SpotifyPlayer(GenericPlayer):

    __name__ = 'Spotify'
    __version__ = '0.0'
    __author__ = 'BadChoice <guitarboy000@gmail.com>'
    __desc__ = 'API to the Spotify Music Player'


    def __init__(self):
        self._dsp = display.Display()
        self._screen  = self._dsp.screen()
        self._root    = self._screen.root
    #   self.error   = error.CatchError()
        self._root.change_attributes(event_mask=(X.PropertyChangeMask))
        self._dsp.flush()
        
    
        self._spotify_task = None
        self._spotify_obj = None
        self._spotify_title = None # Spotify's window title
        
        
        self._init_spotify_data()
        self.song = ""
        self.album = ""
    
    def _init_spotify_data(self):
        """Search the spotify window and initialize the data"""
        tasks = self._root.get_full_property(
                        self._dsp.intern_atom("_NET_CLIENT_LIST"),
                        Xatom.WINDOW
                ).value
        
        is_running = False
        
        for task in tasks:
            obj  = self._dsp.create_resource_object("window", task)
            name = ( obj.get_full_property(self._dsp.intern_atom("_NET_WM_NAME"), 0) or
                     obj.get_full_property(Xatom.WM_NAME, 0) )
            title = getattr(name,'value','')
            if title is not '' and title.startswith('Spotify'):
                obj.change_attributes(event_mask=(
                    X.PropertyChangeMask|X.StructureNotifyMask))
                is_running = True
                self._spotify_task = task
                self._spotify_obj = obj
                self._spotify_title = title
                break
                
        if not is_running and self._spotify_task is not None:
            self._delete_spotify_data()
        
    
    def _update_spotify_title(self):
        name = ( self._spotify_obj.get_full_property(self._dsp.intern_atom("_NET_WM_NAME"), 0) or
                 self._spotify_obj.get_full_property(Xatom.WM_NAME, 0) )
        title = getattr(name,'value','')
        if title is not '' and title.startswith('Spotify'):
            self._spotify_title = title
    
    def _delete_spotify_data(self):
        self._spotify_task = None
        self._spotify_obj = None
        self._spotify_title = None
    
    
    def _update(self):
        while self._dsp.pending_events():
            e = self._dsp.next_event()
            #print e
            
            if e.type == X.DestroyNotify:
                if e.window.id == self._spotify_task:
                    self._delete_spotify_data()
                    #print "Spotify has been closed"
            elif e.type == X.PropertyNotify:
                if e.atom == self._dsp.intern_atom("_NET_CLIENT_LIST"):
                    #print '_NET_CLIENT_LIST'
                    if self._spotify_task is not None:
                        #if hasattr(e, "window") and self._spotify_task == e.window.id:
                            #print 'Spotify seems to have changed'
                        pass
                    else:
                        # print 'Spotify has been started'
                        self._init_spotify_data()
                elif self._spotify_task is not None and e.window.id == self._spotify_task:
                    if e.atom in [Xatom.WM_NAME, self._dsp.intern_atom("_NET_WM_NAME")]:
                        try:
                            self._update_spotify_title()
                            #print 'Spotify has changed the name %s' % self._spotify_title
                        except Xlib.error.BadWindow:
                            #print "BADWINDOW!"
                            pass
    
    def get_song(self):
        self._update()
        # self._spotify_title -> "Spotify \xe2\x80\x93 Title - Artist"
        
        if self._spotify_title is None or self._spotify_title == 'Spotify':
            # Closed or stopped
            return "No Song"
        
        data = self._spotify_title[10:].split(' \xe2\x80\x93 ')
		#print self._spotify_title
		#data = self._spotify_title[10:].split('\x93 ')
        
        if len(data) == 2:
	    #print "A: " + data[0]
	    #print "T: " + data[1]
            return {'artist': data[0], 'title': data[1]}
        else:
            #Unexpected format
            return {'title': self._spotify_title[10:]}

    def get_album(self):					#Get Album

		if self.song != self.get_song()["title"]:

			self.song = self.get_song()["title"]
			artist = self.get_song()["artist"] 
			artist_name = artist.replace(" ","_")
   			artist_name = artist_name.replace("\'","")
			song_name = self.song.replace(" ","_")
   			song_name = song_name.replace("\'","")

			URL = "http://api.lyricsfly.com/api/api.php?i=b544f8356580eb51f-temporary.API.access&a="+ artist_name +"&t="+ song_name 
			#print URL
			web = urllib2.urlopen(URL) 
			try: 
				xml = minidom.parseString(web.read())
			  	self.album = xml.getElementsByTagName("al")[0].childNodes[0].nodeValue
				return self.album
			except:
				self.album = ""
				return ""
			
		else:
			return self.album

    def get_title(self):
        return self.get_song()["title"]

    def get_artist(self):
        return self.get_song()["artist"]
		#return "TEST"

    def is_active(self, dbus_iface):		#Is the player open?
        return True



