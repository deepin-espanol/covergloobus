#!/usr/bin/env python

import gtk
from gtk import gdk

# A Generic API to a Music Player. 
# All Players must extend this class

class GenericPlayer:
	"""
	This class has the basic functions for the player,
	There are some of them that must be implemented for each SpecificPlayer, Please, take a look at BansheePlayer.py for
	an example
	"""
	__name__ 		= 'GenericPlayer'
	__version__ 	= '0.0'
	__author__ 		= 'BadChoice (guitarboy000@gmail.com)'
	__desc__ 		= 'A Generic API to a Music Player. All Players must extend this'
	
	## Variable used to hold the dbus session, this variable cand be used by the specific players
	session_bus = False
	## This variable will be used to store the name of the playing song 
	## <br><b>It has to be updated in the specificPlayer class </b>
	last_song = ""
	active = False
	
	state_handler = None
	
	def set_handler(self, handler):
		self.state_handler = handler
		
	def disconnect(self):
		pass
		
	def get_track(self, data=None):
		pass
	
	def get_player_name(self):
		return self.__name__

    
	## Look if the player is running or not
	## \return True if active or False if not
	def is_active(self, dbus_iface):		#Is the player open?
		pass

	## Connect with the player DBUS 
	def connect(self):							#Connect with dbus
		pass
	
	## \return Name of the song string
	def get_title(self):							#Get Title
		pass
		
	## \return Album of the song string
 	def get_album(self):						#Get Album
		pass

	## \return Artist of the song string
	def get_artist(self):						#Get Artist
		pass
	
	## Returns a 0-5 integer representing the rating
	def get_rating(self):						#Get Rating
		pass

	## \return the path of the album art as string (not URI)
	def get_cover_path(self):					#Get Cover Path
		return ""

	## \return true if the player is running
	def is_playing(self):						# Returns Boolean
		pass

	## \changes song to previous	
	def previous(self ,widget, event):
		pass

	## \Plays or pauses the song	
	def play(self ,widget, event):
		pass  

	## \Changes the song to next
	def next(self ,widget, event):
		pass
