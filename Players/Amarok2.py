#!/usr/bin/env python

#Amarok2

import os
import dbus
from GenericPlayer import GenericPlayer

class Amarok2Player(GenericPlayer):
	__name__ = 'Amarok2'
	__version__ = '0.0'
	__author__ = 'Jaap Broekhuizen <jaapz.b@gmail.com>'
	__desc__ = 'API to Amarok2'
	
	ns = "org.kde.amarok"
	DBUS_NAME   = 'org.kde.amarok'
	DBUS_OBJECT = '/Player'
	
	dbus_object = None;

	def is_active(self, dbus_iface):		#Is the player open?
		if self.ns in dbus_iface.ListNames():
			return True
		else:
			return False

	def connect(self):						#Connect with dbus
		self.session_bus = dbus.SessionBus()
		self.dbus_object = self.session_bus.get_object(self.DBUS_NAME, self.DBUS_OBJECT)

	def get_title(self):					#Get Title
		try: 
			return self.dbus_object.GetMetadata()['title']
		except:
			""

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
