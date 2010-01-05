#!/usr/bin/env python

# QuodLibet

import os
import os.path
import subprocess
import gobject
from GenericPlayer import GenericPlayer

class QuodLibetPlayer(GenericPlayer):
    __name__ = 'QuodLibet'
    __version__ = '0.1'
    __author__ = 'Daniel Ribeiro <danielrmt@gmail.com>'
    __desc__ = 'API to the QuodLibet Music Player'
    
    timeout_id = None

    def is_active(self, dbus_iface):
        '''Is the player open?'''
        return len(self.systemOutput('pgrep quodli')) > 0

    def connect(self):
        self.timeout_id = gobject.timeout_add(1800, self.check_new_song)
        
    def disconnect(self):
        if self.timeout_id:
			gobject.source_remove(self.timeout_id)
			
    def check_new_song(self):
        self.state_handler(track=True)
        return True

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
            dirname = os.path.dirname(filename)
            for base in ('folder', 'cover', 'front', 'Folder', 'Cover', 'Front'):
                filename = os.path.join(dirname, '%s.jpg' % base)
                if os.path.exists(filename):
                    return filename
                filename = os.path.join(dirname, '.%s.jpg' % base)
                if os.path.exists(filename):
                    return filename
            # But it also keeps a small resized in this path
            filename = os.path.expanduser('~/.quodlibet/cover.png')
            if os.path.exists(filename):
                return filename
            return ''
        except:
            return ""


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
            return None
    
    def systemOutput(self, command):
        '''Get output from subprocess'''
        process = subprocess.Popen(command, stdout=subprocess.PIPE, shell=True)
        os.waitpid(process.pid, 0)
        return process.stdout.read().strip()

