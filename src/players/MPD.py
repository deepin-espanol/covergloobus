#!/usr/bin/env python

# Music Player Deamon

import os
try:
	import mpd
except ImportError:
	import common, sys
	#import gtk
	message = common._("python-mpd is non installed.\nInstall it or run covergloobus-config to select another player.")
	common.c.error(message)
	#md = gtk.MessageDialog(None, gtk.DIALOG_MODAL, gtk.MESSAGE_ERROR, gtk.BUTTONS_CLOSE, message)
	#md.run()
	#md.destroy()
	sys.exit(1)
from GenericPlayer import GenericPlayer

class MPDPlayer(GenericPlayer):
	__name__ = 'Music Player Deamon'
	__version__ = '0.0'
	__author__ = 'Jaap Broekhuizen <jaapz.b@gmail.com>'
	__desc__ = 'API to the Music Player Deamon'
	
	client = mpd.MPDClient()

	def connect(self):
		# Can't connect here, have to connect in is_active(), cos else
		# there is no way to check if mpd is running :/
		pass
		
	def is_active(self, dbus_iface):
		# Connect to player
		try:
			status = self.client.status()
			return True
		except:
			self.client.connect("localhost", 6601)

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
