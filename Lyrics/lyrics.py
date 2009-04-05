#!/usr/bin/env python

import urllib
import re
import gtk
import cairo
from gtk import gdk
"""
Class for getting the lyrics of a song, it will have another classes that will implement diferent search engines
"""
class Lyrics:
	"""
	This class crates a window and download the lyrics of the song from http://lyricwiki.org/
	It uses Cairo to draw a nice backgroun and the lyrics
	"""	
	song 	= ""
	win 	= None
	
	# ========================== GET SONG 2============================== #
	def get_song2(self, artist, song):
	
		artist_name = artist.replace(" ","_")
		song_name = song.replace(" ","_")
		URL = "http://lyricwiki.org/" + artist_name + ":" + song_name
		print URL
		web = urllib.urlopen(URL)
		web_code = web.read()
		
		regexp = re.compile ("<div class='lyricbox' >(.*)<p>",re.DOTALL)
		m = re.search(regexp, web_code)

		if m:		
			lyric = m.group(1).replace("<br />", "\n")
			#print lyric		
			self.song = unicode.encode(song) +"\n" + unicode.encode(artist) + "\n\n" + lyric
			return lyric
		else:
			self.song = unicode.encode("No Lyrics for this song found...\n\nIf you have the lyrics frome somewhere else, you can fill them here:\n\n          " + URL + "\n\n\nThanks\n\n")
		
	# ========================== GET SONG ============================== #
	def get_song( self , artist, song ):


		artist_name = artist.replace(" ","_")
		song_name = song.replace(" ","_")

		#proxies = {'http' : 'http://172.20.17.150:80'}
		#opener = urllib.FancyURLopener(proxies)

		#print "http://www.autolyrics.com/lyrics/for/" + song_name + "/by/" + artist_name
		print "http://lyricwiki.org/" + artist_name + ":" + song_name
		#web  = opener.open("http://www.autolyrics.com/lyrics/for/" + song_name + "/by/" + artist_name, "172.20.17.150:80")
		web = urllib.urlopen("http://www.autolyrics.com/lyrics/for/" + song_name + "/by/" + artist_name)

		web_code = web.read()
		regexp = re.compile('<h2>(.+)&nbsp')
		song_found = re.search(regexp, web_code)
		regexp = re.compile('<h3>(.+)</h3>')
		artist_found = re.search(regexp, web_code)
		regexp = re.compile('<p>(.+)</p></td>', re.DOTALL)
		m = re.search(regexp, web_code)
		lyric = m.group(1).replace("<br />", "")

		print song_found.group(1) + " - " + artist_found.group(1)
		
		if song_found.group(1).capitalize() == song.capitalize() and artist_found.group(1).capitalize() == artist.capitalize():
			self.song = lyric
			return lyric
		else:
			self.song = ""
			return None

	# ========================== CREATE WINDOW ============================== #
	def create_window(self):
		self.win = gtk.Window()   
		self.win.set_title('Lyrics')
		self.win.stick()		
		self.win.set_default_size(self.get_width(), self.get_height())				#All desktops
    	#win.set_keep_below(True)													#Keep the window below the others
		self.win.set_decorated(False)												#No Decoration
		self.win.set_property("skip-taskbar-hint", True)							#No Deskbar Entry

   		#win.connect('delete-event', gtk.main_quit)
		self.win.set_app_paintable(True)
		self.win.connect('expose-event',	self.expose)

		self.win.add_events(gdk.BUTTON_PRESS_MASK)
		self.win.connect('button-press-event', self.clicked)
    
		self.win.set_colormap( self.win.get_screen().get_rgba_colormap())						#Set Alpha Screen
		self.win.show_all()
	
	# ========================== EXPOSE EVENT ============================== #
	def expose(self, widget, event):
		(width, height) = widget.get_size()			 	#Get window size
		cr = widget.window.cairo_create()				#Get a cairo context
		
		cr.set_source_rgba(1.0, 1.0, 1.0, 0.0)			#Make the window transparent
		cr.set_operator(cairo.OPERATOR_SOURCE)			#Make the window transparent
		cr.paint()										#Make the window transparent
		cr.set_operator(cairo.OPERATOR_OVER);

		self.draw_background(cr,width,height)	 	#Draw the nice background
		self.draw_lyrics(cr)
	  
		return False

	# ========================== DRAW BACKGROUND ============================== #
	def draw_background(self, cr, w, h):
		x = 0
		y = 0
		r = 15
	
		cr.set_operator(cairo.OPERATOR_OVER);
		cr.set_source_rgba (0, 0, 0, 0.8);			# Background opacity
		
		cr.move_to	( x+r,y )                     	# Move to A
		cr.line_to	( x+w-r,y )                    	# Straight line to B
		cr.curve_to	( x+w-r,y,x+w,y,x+w,y+r )		# Curve to C
		cr.line_to	( x+w,y+h-r )                	# Move to D
		cr.curve_to	( x+w,y+h-r,x+w,y+h,x+w-r,y+h )	# Curve to E
		cr.line_to	( x+r,y+h )                  	# Line to F
		cr.curve_to	( x+r,y+h,x,y+h,x,y+h-r )   	# Curve to G
		cr.line_to	( x,y+r )                      	# Line to H
		cr.curve_to	( x,y+r,x,y,x+r,y)      		# Curve to G
		cr.fill		( )    

	# ========================== DRAW LYRICS ============================== #
	def draw_lyrics(self,cr):
		cr.save()

		cr.move_to(20,20)
		cr.select_font_face("Lucida Grande", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
		cr.set_font_size(12)
		y = 20
		for line in self.song.splitlines():
			cr.move_to(19,y)						#Shadow
			cr.set_source_rgba(0.0, 0.0, 0.0,0.9)	#Shadow
			cr.show_text(unicode(line, "utf-8"))	#Shadow
			cr.move_to(20,y)						#Normal
			cr.set_source_rgb(1.0, 1.0, 1.0)		#Normal
			cr.show_text(unicode(line, "utf-8"))	#Normal

			y = y + 15		
		cr.restore()
		
	# ========================== GET HEIGHT ============================== #
	def get_height(self):
		if self.song == "":
			return 10
		else:
			return int(self.song.count("\n")*17)

	# ========================== GET WIDTH ============================== #
	def	get_width(self):
		if self.song == "":
			print "No Song so we return 10"
			return 10
		else:
			size = 0
			for line in self.song.splitlines():
				if len(line) > size:
					size = len(line)
					#print line
					#print len(line)
			return size * 8  			#Need to find this value
	
	# ========================= CLICKED ===================================== #
	## 
	## @param widget Main Application window
	## @param event Clicked Event
	## @return None
	##
	## This function starts a draw when the window is clicked
	def clicked(self,widget, event):
		if event.button == 2:
			self.win.destroy()
		else:
			self.win.begin_move_drag(event.button, int(event.x_root), int(event.y_root), event.time)

