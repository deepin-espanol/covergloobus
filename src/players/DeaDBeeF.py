# Copyright (C) 2009-2010 Gloobus Developers
#
#This program is free software; you can redistribute it and/or
#modify it under the terms of the GNU General Public License
#as published by the Free Software Foundation; either version 2
#of the License, or (at your option) any later version.
#
#This program is distributed in the hope that it will be useful,
#but WITHOUT ANY WARRANTY; without even the implied warranty of
#MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#GNU General Public License for more details.
#
#You should have received a copy of the GNU General Public License
#along with this program; if not, write to the Free Software
#Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301, USA.

import os
import common
import gobject
import subprocess
from GenericPlayer import GenericPlayer
from common import Track
from common import c
from common import _

class DeaDBeeFPlayer(GenericPlayer):
    __name__ = 'DeaDBeeF'
    __version__ = '0.1'
    __author__ = 'Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = _('DeaDBeeF plugin')
    
    timeout_id = None

    last_track = Track()

    def __init__(self, d=None):
        GenericPlayer.__init__(self,d)

    def connect(self):
        if not self.timeout_id:
            c.debug('DeaDBeeF: registering timeout')
            self.update()
            self.timeout_id = gobject.timeout_add(2000, self.update)
        if self.timeout_id:
            return True
        return False
   
    def disconnect(self):
        if self.timeout_id:
            self.state_handler(state='stopped')
            c.debug('DeaDBeeF: removing timeout')
            gobject.source_remove(self.timeout_id)
            
    def update(self):
        track = self.get_track()
        if track.title != self.last_track.title or track.artist != self.last_track.artist or track.album != self.last_track.album:
            self.last_track = track
            self.state_handler(track=self.last_track)
        return True
        
    def get_track(self):
        p = subprocess.Popen(['deadbeef', '--nowplaying','%a / %t / %b / %n / %y'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        data = p.communicate()[0]
        data = data.split(" / ")
        track = Track()

        if data[0] == 'nothing':
            return track

        try:
            track.artist = data[0]
        except:
            track.artist = ''
            
        try:
            track.title = data[1]
        except:
            track.title = ''
            
        try:
            track.album = data[2]
        except:
            track.album = ''
            
        try:
            track.tracknumber = data[3]
        except:
            track.tracknumber = 0
            
        try:
            track.year = data[4]
        except:
            track.year = ''
        
        return track
        
    def is_active(self):
        return True
    
    def get_title(self):
       return self.last_track.title
    
    def get_album(self):
        return self.last_track.album
        
    def get_artist(self):
        return self.last_track.artist

    def get_state(self, update=True):
        return 'paused' #this is ugly but there is no way to know player state for now
        
    def is_playing(self):
        return False
        #self.update()
        #if self.last_state == 'playing':
        #    return True
        #else:
        #    return False
            
    def previous(self,widget,event):
        subprocess.Popen(['deadbeef', '--prev'])
        
    def next(self,widget,event):
        subprocess.Popen(['deadbeef', '--next'])
        
    def play(self,widget,event):
        return #we need to know state to call --play or --pause, but there is now way to know state
        #subprocess.Popen(['deadbeef', '--toggle-pause'])
