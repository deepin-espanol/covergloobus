#!/usr/bin/env python

# QuodLibet

import os
import os.path
import dbus
import subprocess
from GenericPlayer import GenericPlayer
from common import Track

class QuodLibetPlayer(GenericPlayer):
    __name__ = 'QuodLibet'
    __version__ = '0.1'
    __author__ = 'Daniel Ribeiro <danielrmt@gmail.com>, Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = 'API to the QuodLibet Music Player'
    
    DBUS_NAME   = 'net.sacredchao.QuodLibet'
    DBUS_OBJECT = '/net/sacredchao/QuodLibet'
    
    dbus_object = None

    def is_active(self):
        if self.DBUS_NAME in self.dbus.ListNames():
            return True
        else:
            return False

    def connect(self):
        self.dbus_object = dbus.SessionBus().get_object(self.DBUS_NAME, 
            self.DBUS_OBJECT)
        if not self.connected:
            dbus.SessionBus().add_signal_receiver(self.playing_handler, 
                "Unpaused", self.DBUS_NAME, 
                self.DBUS_NAME, self.DBUS_OBJECT)
            dbus.SessionBus().add_signal_receiver(self.paused_handler, 
                "Paused", self.DBUS_NAME, 
                self.DBUS_NAME, self.DBUS_OBJECT)
            dbus.SessionBus().add_signal_receiver(self.song_changed_handler, 
                "SongStarted", self.DBUS_NAME, 
                self.DBUS_NAME, self.DBUS_OBJECT)
            self.connected = True
        return True
            
    def disconnect(self):
        if self.connected:
            dbus.SessionBus().remove_signal_receiver(self.playing_handler, 
                "Unpaused", self.DBUS_NAME, 
                self.DBUS_NAME, self.DBUS_OBJECT)
            dbus.SessionBus().remove_signal_receiver(self.paused_handler, 
                "Paused", self.DBUS_NAME, 
                self.DBUS_NAME, self.DBUS_OBJECT)
            dbus.SessionBus().remove_signal_receiver(self.song_changed_handler, 
                "SongStarted", self.DBUS_NAME, 
                self.DBUS_NAME, self.DBUS_OBJECT)
            self.connected = False

    def get_title(self):
        '''Get title'''
        try:
            return self.getProperty('title')
        except:
            return ""

    def get_album(self):
        '''Get album'''
        try:
            return self.getProperty('album')
        except:
            return ""
        
    def get_artist(self):
        '''Get artist'''
        try:
            return self.getProperty('artist')
        except:
            return ""

    def get_rating(self):
        '''Get rating'''
        try:
            return int(self.getProperty('~#rating'))
        except:
            return ""

    def get_cover_path(self):
        '''Get cover path'''
        try:
            # QuodLibet uses a picture in the file directory as the cover
            filename = self.getProperty('~filename')
            filename = self.search_cover(filename, None, False)
            if filename:
                return filename
            # But it also keeps a small resized in this path
            filename = os.path.expanduser('~/.quodlibet/cover.png')
            if os.path.exists(filename):
                return filename
        except:
            pass
        return ''


    def is_playing(self):
        '''Is playing?'''
        return self.systemOutput('quodlibet --status')[0:7] == 'playing'


    def previous(self ,widget, event):
        '''Go to previous music'''
        os.system('quodlibet --previous')

    def play(self ,widget, event):
        '''Toggle playing/paused'''
        os.system('quodlibet --play-pause')
 

    def next(self ,widget, event):
        '''Go to next music'''
        print "Next" 
        os.system('quodlibet --next')

    #PRIVATE METHODS
    def getProperty(self, name):
        '''Get playing music property'''
        try:
            return self.systemOutput('quodlibet --print-playing "<%s>"' % name)
        except:
            return ''
    
    def systemOutput(self, command):
        '''Get output from subprocess'''
        process = subprocess.Popen(command, stdout=subprocess.PIPE, shell=True)
        os.waitpid(process.pid, 0)
        return process.stdout.read().strip()
        
    def get_track(self, data=None):
        if not data:
            data = self.dbus_object.CurrentSong()
        
        track = Track(
            title = data['title'],
            album = data['album'],
            artist= data['artist'],
            rating= round(float(data['~#rating'])),
            genre = data['genre'],
            date  = data['date'],
            cover = self.get_cover_path()
        )
        return track
        
    # ================= HANDLERS ==================== #
    def playing_handler(self):
        self.state_handler(state='playing')
    def paused_handler(self):
        self.state_handler(state='paused')
            
    def song_changed_handler(self, message):
        track = self.get_track(message)
        self.state_handler(track=track)

