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

'''
Audacious2
I have NOT tested this with Audacious 1.5!
There is no guarantee it will or won't work with Audacious < 2
'''

import os
import dbus
import urllib
from GenericPlayer import GenericPlayer
from common import Track

class Audacious2Player(GenericPlayer):
	__name__ = 'Audacious2'
	__version__ = '0.1'
	__author__ = 'Jaap Broekhuizen <jaapz.b@gmail.com>, Alexandr Grigorcea <cahr.gr@gmail.com>'
	__desc__ = 'API to the Audacious Media Player'
	
	DBUS_NAME   = 'org.mpris.audacious'
	DBUS_OBJECT = '/Player'
	
	dbus_object = None;

	def is_active(self):
		if self.DBUS_NAME in self.dbus.ListNames():
			return True
		else:
			return False

	def connect(self):
		self.session_bus = dbus.SessionBus()
		self.dbus_object = self.session_bus.get_object(self.DBUS_NAME, 
			self.DBUS_OBJECT)
		if not self.connected:
			self.session_bus.add_signal_receiver(self.playing_changed_handler, 
				"StatusChange", 'org.freedesktop.MediaPlayer', 
				'org.mpris.audacious', '/Player')
			self.session_bus.add_signal_receiver(self.song_changed_handler, 
				"TrackChange", 'org.freedesktop.MediaPlayer', 
				'org.mpris.audacious', '/Player')
			self.connected = True
		return True
			
	def disconnect(self):
		if self.connected:
			self.session_bus.remove_signal_receiver(self.playing_changed_handler, 
				"StatusChange", 'org.freedesktop.MediaPlayer', 
				'org.mpris.audacious', '/Player')
			self.session_bus.remove_signal_receiver(self.song_changed_handler, 
				"TrackChange", 'org.freedesktop.MediaPlayer', 
				'org.mpris.audacious', '/Player')
			self.connected = False

	def get_title(self):					#Get Title
		try: 
			return self.dbus_object.GetMetadata()['title']
		except:
			return ""

	def get_album(self):					#Get Album
		try: 
			return self.dbus_object.GetMetadata()['album']
		except:
			""
		
	def get_artist(self):					#Get Artist
		try: 
			return self.dbus_object.GetMetadata()['artist']
		except:
			""

	def get_rating(self):					#Get Rating
		try: 
			return self.dbus_object.GetMetadata()['rating']
		except:
			""
	
	def get_cover_path(self, filename=False):
		try:
			if not filename:
				filename = self.dbus_object.GetMetadata()['location']
			filename = self.search_cover(filename)
			if filename:
				return filename
		except:
			pass
		return ''
		

	def is_playing(self):
		if self.now_playing() == "":
			return False
		else:
			return True

	def previous(self, widget, event):
		self.dbus_object.Prev()

	def play(self, widget, event):
		self.dbus_object.Pause()

	def next(self, widget, event):
		self.dbus_object.Next()
		
	def get_track(self, data=None):
		if not data:
			data = self.dbus_object.GetMetadata()
		
		track = Track(
			title=data['title'],
			album=data['album'],
			artist=data['artist'],
			rating=0,
			cover=self.get_cover_path(data['location'])
		)
		track.cover = urllib.unquote(track.cover.encode('utf-8'))
		return track
		
		# ============ HANDLERS ==================== #
	def playing_changed_handler(self, message):
		state = int(message[0])
		if state == 0:
			self.state_handler(state='playing')
		elif state == 1:
			self.state_handler(state='paused')
		elif state == 2:
			self.state_handler(state='stopped')
        	
	def song_changed_handler(self, message):
		track = self.get_track(message)
		self.state_handler(track=track)
