#!/usr/bin/env python

# Music Player Deamon

import os
import common
try:
    import mpd
except ImportError:
    import sys
    message = common._("python-mpd is non installed.\nInstall it or run covergloobus-config to select another player.")
    common.c.error(message)
    sys.exit(1)
from GenericPlayer import GenericPlayer

class MPDPlayer(GenericPlayer):
    __name__ = 'Music Player Deamon'
    __version__ = '0.0'
    __author__ = 'Jaap Broekhuizen <jaapz.b@gmail.com>'
    __desc__ = 'API to the Music Player Deamon'
    
    client = mpd.MPDClient()
    timeout_id = None

    def connect(self):
        self.timeout_id = gobject.timeout_add(2000, self.check_new_song)
        return True
   
    def disconnect(self):
        if self.timeout_id:
            gobject.source_remove(self.timeout_id)
            
    def check_new_song(self):
        self.state_handler(track=True)
        return True
        
    def get_track(self):
        data = self.client.currentsong()
        print data
        track = Track(
            title  = self.get_title(),
            album  = self.get_album(),
            artist = self.get_artist())
        return track
        
    def is_active(self):
        # Connect to player
        try:
            status = self.client.status()
            return True
        except:
            try:
                self.client.connect("localhost", 6601)
            except:
                common.c.error('Unable to connect to MPD daemon')
                return False

        # Check status
        try:
            self.client.status()
            return True
        except:
            return False
    
    def get_title(self):
        # Get title
        var = self.client.currentsong()
        if 'title' in var:
            title = str(var['title'])
            return title
        else:
            return ""
    
    def get_album(self):
        # Get Album
        var = self.client.currentsong()
        if 'album' in var:
            album = str(var['album'])
            return album
        else:
            return ""
        
    def get_artist(self):
        # Get Artist
        var = self.client.currentsong()
        if 'artist' in var:
            artist = str(var['artist'])
            return artist
        else:
            return ""
        
    def is_playing(self):
        # Is the player playing?
        status = str(self.client.status())
        if status['state'] == "play":
            return status
        else:
            return False
            
    def previous(self,widget,event):
        # Previous song
        self.client.previous()
        
    def next(self,widget,event):
        # Next song
        self.client.next()
        
    def play(self,widget,event):
        # Toggle play/pause
        status = self.client.status()
        if status['state'] == "play":
            self.client.pause(1)
        else:
            self.client.pause(0)
