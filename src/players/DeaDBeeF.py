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

from common import _
from common import c
from common import State
from common import Track
from common import COVER, STATE, TIME, TRACK
from GenericPlayer import CliPlayer

class DeaDBeeFPlayer(CliPlayer):
    __name__ = 'DeaDBeeF'
    __version__ = '0.1'
    __author__ = 'Alexandr Grigorcea <cahr.gr@gmail.com>'
    __desc__ = _('DeaDBeeF plugin')

    COMMAND = 'deadbeef-main'

    _data = ''
    _state = State.STOPPED
    _track = Track()

    def update(self):
        p = subprocess.Popen(['deadbeef', '--nowplaying','%t/%b/%a/%n/%y/%l'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        data = p.communicate()[0]

        if data == 'nothing':
            if self._state != State.STOPPED:
                self._state = State.STOPPED
                self.cg.update(STATE, State.STOPPED)
        else:
            if self._state != State.PLAYING:
                self._state = State.PLAYING
                self.cg.update(STATE, State.PLAYING)

            if data != self._data:
                self._data = data
                self._track = self._get_track(data)
                self.cg.update(TRACK, self._track)

        return True

    def _get_track(self, string):
        vals = string.split('/')
        data = {}
        i = 0
        for key in ('title', 'album', 'artist', 'tracknumber', 'year', 'length'):
            try:
                data[key] = vals[i]
                i += 1
            except:
                pass

        return Track(**data)


    def get_track(self):
        return self._track

    def get_state(self, update=True):
        return self._state

    def previous(self):
        subprocess.Popen(['deadbeef', '--prev'])

    def next(self):
        subprocess.Popen(['deadbeef', '--next'])

    def play(self):
        return #we need to know state to call --play or --pause, but there is now way to know state
        #subprocess.Popen(['deadbeef', '--toggle-pause'])
