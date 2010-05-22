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

class MOCPlayer(GenericPlayer):
    __name__ = 'MOC'
    __version__ = '0.1'
    __author__ = 'Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = _('MOC (Music On Console) plugin')
    
    timeout_id = None

    last_track = Track()
    last_state = 'stopped'

    def __init__(self, d=None):
        GenericPlayer.__init__(self,d)

    def connect(self):
        if not self.timeout_id:
            c.debug('MOC: registering timeout')
            self.update()
            self.timeout_id = gobject.timeout_add(2000, self.update)
        if self.timeout_id:
            return True
        return False
   
    def disconnect(self):
        if self.timeout_id:
            self.state_handler(state='stopped')
            c.debug('MOC: removing timeout')
            gobject.source_remove(self.timeout_id)
            
    def update(self):
        p = subprocess.Popen(['mocp', '--info'], stdout=subprocess.PIPE)
        data = p.communicate()[0].split("\n")
        try:
            state = data[0].split(': ')[1]
        except:
            state = 'closed'
        if state != self.last_state:
            self.last_state = state
            self.state_handler(state=self.get_state(False))
        
        try:
            artist = data[3].split(': ')[1]
        except:
            artist = ''
        try:
            title = data[4].split(': ')[1]
        except:
            title = ''
        try:
            album = data[5].split(': ')[1]
        except:
            album = ''
        
        if artist != self.last_track.artist or album != self.last_track.album:
            try:
                file = data[1].split(': ')[1]
                self.last_track.cover = self.search_cover(file, unquote=False)
            except:
                self.last_track.cover = ''
            self.last_track.title = title
            self.last_track.artist = artist
            self.last_track.album = album
            self.state_handler(track=self.last_track)
        elif title != self.last_track.title:
            self.last_track.title = title
            self.state_handler(track=self.last_track)
        return True
        
    def get_track(self):
        p = subprocess.Popen(['mocp', '--info'], stdout=subprocess.PIPE)
        data = p.communicate()[0].split("\n")
        track = Track()

        try:
            track.artist = data[3].split(': ')[1]
        except:
            track.artist = ''
        try:
            track.title = data[4].split(': ')[1]
        except:
            track.title = ''
        try:
            track.album = data[5].split(': ')[1]
        except:
            track.album = ''

        try:
            file = data[1].split(': ')[1]
            track.cover = self.search_cover(file, unquote=False)
        except:
            track.cover = ''
        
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
        if update:
            self.update()
        if self.last_state == 'PLAY':
            return 'playing'
        if self.last_state == 'PAUSE':
            return 'paused'
        if self.last_state == 'STOP':
            return 'stopped'
        
    def is_playing(self):
        self.update()
        if self.last_state == 'playing':
            return True
        else:
            return False
            
    def previous(self,widget,event):
        subprocess.Popen(['mocp', '--previous'])
        
    def next(self,widget,event):
        subprocess.Popen(['mocp', '--next'])
        
    def play(self,widget,event):
        subprocess.Popen(['mocp', '--toggle-pause'])
