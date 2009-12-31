#!/usr/bin/env python

#  CoverGloobus by BadChoice <guitarboy000@gmail.com>
#  - Reused a lot of code from NowPlaying Screenlet done by Magicrobomonkey and modified by Vrunner
#
# INFO:
# - a simple viewer for currently playing and lyrics searcher
# - Webpage: http://launchpad.net/covergloobus
# - Blog:	 http://gloobus.wordpress.com
# - Donate:  guitarboy000@gmail.com via PayPal
# 
# TODO:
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


#All imports we need
import sys
import gobject
import pango
import pygtk
pygtk.require('2.0')
import gtk
from gtk import gdk
import cairo
import os.path
import ConfigParser
import os
import dbus
from dbus.mainloop.glib import DBusGMainLoop
import subprocess
import gettext
import config
import WEBServices

from docky import*
from colors import *
from ui import *
from about import *

#print os.path.abspath(os.path.dirname(sys.argv[0]))

sys.path.append(os.path.abspath(os.path.dirname(sys.argv[0])) + "/players")
from GenericPlayer import *


sys.path.append(os.path.abspath(os.path.dirname(sys.argv[0])) + "/lyrics")
from lyrics import *


sys.path.append(os.path.abspath(os.path.dirname(sys.argv[0])) + "/tabs")
from tabs import *

if gtk.pygtk_version < (2,10,0):
    g.error("PyGtk 2.10.0 or later required")
    raise SystemExit

#=====================================================================================#
#=								 COVER GLOOBUS MAIN CLASS							==#
#=====================================================================================#
class CoverGloobus:

	win 		= None
	config 		= None
	UIManager 	= None
	dbus_iface 	= None
	player 		= None
	configprcs  = None
	dockyManager = None
	
	def init(self):

		homedir = os.path.expanduser("~")
		self.config = ConfigParser.SafeConfigParser({'bar': 'Life', 'baz': 'hard'})

		#Check if there is a config file, if not, create one with defaults
		f = homedir + '/.config/CoverGloobus/CoverGloobus.cfg'
		if os.path.isfile(f):
			self.config.read(f)
		else:
			self.config = self.default_config(self.config)

		self.UIManager = UI(self.win,g)  
		self.UIManager.load_xml(os.path.abspath(os.path.dirname(sys.argv[0])) +"/themes/"+ self.config.get("Theme","name") + "/skin.xml")   

		DBUS_NAME = "org.freedesktop.DBus"
		DBUS_OBJECT = "/org/freedesktop/DBus"

		dbus.set_default_main_loop(DBusGMainLoop(set_as_default=True))		#SET Global dbus main loop
		session_bus = None
		session_bus = dbus.SessionBus()
		dbus_object = session_bus.get_object(DBUS_NAME, DBUS_OBJECT)
		self.dbus_iface = dbus.Interface(dbus_object, DBUS_NAME)
		#print dbus_iface.ListNames()


		#print "player = " +  config.get("Player","name") + "Player()"
		exec "from "+ self.config.get("Player","name") + " import *"			#Import player
		exec "self.player = " + self.config.get("Player","name") + "Player()"	#Create the player 
		g.debug("Player: "+ self.config.get("Player","name"))
		g.debug("Theme: "+ self.config.get("Theme","name"))

		if self.player.is_active(self.dbus_iface):
			self.player.active = True
			self.player.connect()
		else:
			g.warning("Player not started")


	# ===================================== DEFAULT CONFIG ============================== #
	def default_config(self,config):
		g.warning("Using default Configuration")
		config.add_section('StartPosition')
		config.add_section('Theme')
		config.add_section('Player')
		config.add_section('Lyrics')
		config.add_section('Tabs')
		config.add_section('AmazonCovers')
		config.add_section('Docky')
		config.add_section('DesktopStick')
		config.set('StartPosition', 'x', 		"20")
		config.set('StartPosition', 'y', 		"20")
		config.set('StartPosition', 'ontop',	"0")
		config.set('Theme',			'name',  	'BadChoice')
		config.set('Player', 		'name',		'Rhythmbox')		
		config.set('Lyrics', 		'name', 	'lyricswikia')
		config.set('Tabs', 			'name', 	'ultimateguitar')
		config.set('AmazonCovers', 	'value', 	'1')
		config.set('Docky', 		'value', 	'0')
		config.set('DesktopStick',	'value',	'1')
	
		homedir = os.path.expanduser("~")

		d = os.path.dirname(homedir + '/.config/CoverGloobus/CoverGloobus.cfg')
		g.debug("Configuration dir path" + d)
		if not os.path.exists(d):
				g.warning("Create configuration directory")
				os.makedirs(d)
			

		f = open(homedir + '/.config/CoverGloobus/CoverGloobus.cfg', 'wb')
		config.write(f)
		f.close()
	
		return config
		
	# ===================================== CLICKED ===================================== #
	## 
	## @param widget Main Application window
	## @param event Clicked Event
	## @return None
	##
	## This function mask the buttons from mouse
	def clicked(self, widget, event):
		    g.debug("Button Pressed: " + str(event.button))
		    try:
			if event.button == 2:
				l = Lyrics(self.config,g)
				l.show_lyrics(self.player.get_artist(), self.player.get_title());

			elif event.button == 1:
				stick = int(self.config.get("DesktopStick", "value"))
				if stick == 0:
					g.debug("Moving")
					self.win.begin_move_drag(event.button, int(event.x_root), int(event.y_root), event.time)
				else:
					g.debug("Sticked to desktop, can't move!")

			elif event.button == 3:
					g.debug("Right Button Pressed, Launch menu")
					self.menu(event)
					
		    except UnicodeError: 
				print "Unicode title"

	# ===================================== PRESSED ===================================== #
	## 
	## @param widget Main Application window
	## @param event Pressed Event
	## @return None
	##
	## This function mask the key pressed by keyboard
	def keypressed(self, widget, event):
		    #try:
			#print event.keyval
			global k_ctrl
			global ontop
			if event.keyval == 65507:
				g.debug("Keypress: CONTROL")
				k_ctrl=True
			if event.keyval == 65307:
				g.debug("Keypress: ESC")
				save_pos = self.win.get_position()
				self.config.set('StartPosition', 'x', str(save_pos[0]))
				self.config.set('StartPosition', 'y', str(save_pos[1]))
				self.config.set('StartPosition', 'ontop', str(int(ontop)))

				homedir = os.path.expanduser("~")
				f = open(homedir + '/.config/CoverGloobus/CoverGloobus.cfg', 'wb')
				self.config.write(f)
				g.debug("Position saved")
				gtk.main_quit()
			elif event.keyval == 116 or event.keyval == 84:
				#t or T
				g.debug("Keypress: t or T")
				ontop=not ontop
				self.win.set_keep_above(ontop)
				k_ctrl=False

		    #except: 
			#	print "Keypress error"

	# ===================================== MENU ===================================== #
	## 
	## @param widget Main Application window
	## @param event Pressed Event
	## @return None
	##
	## This function creates and shows the menu
	def menu(self,event):
		menu 	= gtk.Menu();
		lyrics 	= gtk.MenuItem(_("Show Lyrics"));
		tabs 	= gtk.MenuItem(_("Show Tabs"));
		config 	= gtk.MenuItem(_("Configure"));
		stick 	= gtk.CheckMenuItem(_("Stick to desktop"));
		blog 	= gtk.MenuItem(_("Blog"));
		donate 	= gtk.MenuItem(_("Donate"));
		bug 	= gtk.MenuItem(_("Report a Bug"));
		about 	= gtk.MenuItem(_("About"));
		quit 	= gtk.MenuItem(_("Quit"));

		menu.append (lyrics);
		menu.append (tabs);
		menu.append (config);
		menu.append (stick);
		menu.append (blog);
		menu.append (donate);
		menu.append (bug);
		menu.append (about);
		menu.append (quit);
        
		stick.set_active(int(self.config.get("DesktopStick","value")))
        
		lyrics.connect 	('button-press-event', self.menu_option_lyrics);
		tabs.connect 	('button-press-event', self.menu_option_tabs);
		config.connect 	('button-press-event', self.menu_option_config);
		stick.connect   ("activate"          , self.menu_option_stick)
		blog.connect	('button-press-event', self.menu_option_blog);
		donate.connect	('button-press-event', self.menu_option_donate);
		bug.connect		('button-press-event', self.menu_option_bug);
		about.connect	('button-press-event', self.menu_option_about);
		quit.connect	('button-press-event', self.menu_option_quit);

		menu.show_all();
		menu.popup(None,None,None,3,event.get_time(),0);

	# ===================================== MENU OPTION===================================== #
	##
	def menu_option_lyrics(self,widget,event):
		l = Lyrics(self.config,g)
		l.show_lyrics(self.player.get_artist(), self.player.get_title());

	def menu_option_tabs(self,widget,event):
	    t = Tabs(self.config,g)
	    t.show_tabs(self.player.get_artist(), self.player.get_title())

	def menu_option_config(self,widget,event):
		g.debug("MENU OPTION: config")
		#sys.path.append(os.path.abspath(os.path.dirname(sys.argv[0])));
		os.system("python "+ os.path.abspath(os.path.dirname(sys.argv[0])) + "/covergloobus-config.py " + str(os.getpid()) + " &");
        
	def menu_option_stick(self,widget):
		if widget.active:
			self.config.set('DesktopStick', 'value', '1')
		else:
			self.config.set('DesktopStick', 'value', '0')

	def menu_option_blog(self,widget,event):
		os.system("gnome-open http://gloobus.wordpress.com/");

	def menu_option_donate(self,widget,event):
		os.system("gnome-open \"https://www.paypal.com/cgi-bin/webscr?cmd=_donations&business=guitarboy000%40gmail%2ecom&item_name=Gloobus%2c%20A%20Quicklook%20for%20linux&no_shipping=0&no_note=1&tax=0&currency_code=EUR&lc=US&bn=PP%2dDonationsBF&chars\"");

	def menu_option_bug(self,widget,event):
		os.system("gnome-open https://bugs.launchpad.net/covergloobus");

	def menu_option_about(self,widget,event):
		a = about()
		a.create()

	def menu_option_quit(self,widget,event):
		save_pos = self.win.get_position()
		self.config.set('StartPosition', 'x', str(save_pos[0]))
		self.config.set('StartPosition', 'y', str(save_pos[1]))
		self.config.set('StartPosition', 'ontop', str(int(ontop)))
		homedir = os.path.expanduser("~")
		f = open(homedir + '/.config/CoverGloobus/CoverGloobus.cfg', 'wb')
		self.config.write(f)
		g.debug("Position saved")
		gtk.main_quit()
	

	# ===================================== EXPOSE ===================================== #
	## 
	## @param widget Main Application window
	## @param event Expose Event
	## @return None
	##
	## This function draws the theme
	## It draws a black background then, gets the new information and finally draws each item in the theme config file
	## 
	def expose(self, widget, event):
		global supports_alpha

		(width, height) = widget.get_size()			#Get window size
		cr = widget.window.cairo_create()			#Get a cairo context
		
	   
		cr.set_source_rgba(1.0, 1.0, 1.0, 0.0)		#Make the window transparent
		cr.set_operator(cairo.OPERATOR_SOURCE)		#Make the window transparent
		cr.paint()									#Make the window transparent
		cr.set_operator(cairo.OPERATOR_OVER);

		#draw_nice_background(cr,width,height)	 	#Draw the nice background
  
		title=""
		album=""
		artist=""
		rating=0
	
		if self.UIManager.titlename_item and self.player.get_title():
			title = self.player.get_title()
			self.UIManager.titlename_item.set_text(title)

		if self.UIManager.albumname_item and self.player.get_album():
			album = self.player.get_album()
			self.UIManager.albumname_item.set_text(album)
		
		if self.UIManager.artistname_item and self.player.get_artist():
			artist = self.player.get_artist()
			self.UIManager.artistname_item.set_text(artist)

		if self.UIManager.rating_item and self.player.get_rating():					#Theme has rating and audio gives it
			rating = self.player.get_rating()
			self.UIManager.rating_item.set_rating(rating)
		elif self.UIManager.rating_item:
			self.UIManager.rating_item.set_rating(rating)
			
		for i in self.UIManager.items[:]:						#Draw each interface item
		    i.draw(cr)
	
		#update Docky
		if self.dockyManager:
			self.dockyManager.set_title(artist,title)
	
		return False

	# ===================================== Reset info ===================================== #
	##
	## This function resets the info so when the player is closed the data is cleared
	def reset_info(self):
		if self.UIManager.titlename_item:
			self.UIManager.titlename_item.set_text("")

		if self.UIManager.albumname_item:
			self.UIManager.albumname_item.set_text("")
		
		if self.UIManager.artistname_item:
			self.UIManager.artistname_item.set_text("")

		if self.UIManager.rating_item:
			self.UIManager.rating_item.set_rating(0)
		
		if self.UIManager.albumcover_item:	
			self.UIManager.albumcover_item.set_image(None)
		
		if self.dockyManager:
			self.dockyManager.set_cover("")
	# ===================================== Draw Nice Backgroun ===================================== #
	## 
	## @param cr Cairo context
	## @param w width of the rectangle to draw
	## @param h height of the rectangle to draw
	## @return None
	##
	## This function draws a nice semiblack background using cairo, this function is very useful to see the dimensions
	## of the window when creating a theme
	##
	def draw_nice_background(self,cr,w,h):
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

		
	# ===================================== IF THE SONG CHANGED, UPDATE SCREEN ======= #
	## @param win The Gtk window widget so the redraw can be launched
	## @return Allways true, since is a gtk timeout, if a false is returned the timeout function is not called anymore
	##
	## This function is called every <b>2 seconds</b>, firsts checks if player is active,
	## Then checks the status and if it is playing then will it will launch a screen redraw
	## The redraw function will get the new information
	##
	def check_new_song(self,win):
			
		if self.player.is_active(self.dbus_iface):

			if not self.player.active: 
				g.info("Player Active")
				self.player.active = True
				self.player.connect()
			
			
			if self.player.get_title() != self.player.last_song:
				self.player.last_song = self.player.get_title()

				if self.dockyManager:
					self.dockyManager.set_waiting()
				
				if self.UIManager.albumcover_item:
					#get the vars we need
					cover =  self.player.get_cover_path()
					artist = self.player.get_artist()
					album =  self.player.get_album()
					
					#================================= GETTING COVER FROM AMAZON ============================== #
					g.debug("COVER PATH:"+ cover)
					if ( cover=="" or os.path.exists(cover)==False ):
					#if (True):
						g.debug("No cover given")
						if int(self.config.get("AmazonCovers", "value")) == 1:
							g.debug("Try to download cover")
							cover = WEBServices.amazon_download_cover(artist, album, g)
						else:
							g.debug("No download (in config)")
							cover = ""

					self.UIManager.albumcover_item.set_image(cover)
			
					
				if self.dockyManager:
					self.dockyManager.connect()			#If its still not connecte :D
					self.dockyManager.set_cover(cover)
					self.dockyManager.unset_waiting()
										
				
				self.win.window.invalidate_rect((0,0,self.UIManager.get_width(),self.UIManager.get_height()),False)
				try:
					g.info(_("Song Changed: " + self.player.last_song))
				except:
					g.warning("Song Changed ???")
		else:
			g.debug("Player not started")

		if not self.player.is_active(self.dbus_iface) and self.player.active:
			g.warning("Player Stopped")
			self.player.active = False
			self.player.last_song = ""
			self.reset_info()
			self.win.window.invalidate_rect((0,0,self.UIManager.get_width(),self.UIManager.get_height()),False)
			
		
		return True

	
	# ===================================== Set Callbacks ======= #
	## This function is called every <b>2 seconds</b>, firsts checks if player is active,
	## Then checks the status and if it is playing then will it will launch a screen redraw
	## The redraw function will get the new information
	##
	def set_player_control_callbacks(self):

		if self.UIManager.playercontrols_item:
			if self.UIManager.playercontrols_item.prev_button:
				self.UIManager.playercontrols_item.prev_button.connect	('button-press-event',self.player.previous)

			if self.UIManager.playercontrols_item.play_pause_button:
				self.UIManager.playercontrols_item.play_pause_button.connect('button-press-event',self.player.play)

			if self.UIManager.playercontrols_item.next_button:
				self.UIManager.playercontrols_item.next_button.connect	('button-press-event',self.player.next)

	def docky_connect(self):
		self.dockyManager.connect()
		self.dockyManager.create_menu()
		self.dockyManager.bind_signals()
		
	# ===================================== MAIN ===================================== #
	## Main function
	## It creates the window depending on the config file and then runs the main gtk bucle 
	## It creates a timeout of 2 seconds to call <b>check_new_song</b> function
	def main(self):
		global k_ctrl
		global ontop		
		k_ctrl=False		##
		
		self.win = gtk.Window()   
		self.win.set_title('CoverGloobus')

		self.init()							#Initialize Player Theme and Dbus
		
		self.win.set_default_size(self.UIManager.get_width(), self.UIManager.get_height())			#Window Size
		self.win.move (int(self.config.get("StartPosition","x")),int(self.config.get("StartPosition","y")))			#Start position
		self.win.stick()															#All desktops
		#win.set_keep_below(True)													#Keep the window below the others
		self.win.set_decorated		(False)											#No Decoration

		#If docky, show in taskbar, if not, don't show
		if self.config.get("Docky","value") == "1":
			self.dockyManager 		= docky(self, g)
			gobject.timeout_add 	(4000, self.docky_connect)
		else:
			self.win.set_property	("skip-taskbar-hint", True)						#No Deskbar Entry
		

		self.win.connect			('delete-event', gtk.main_quit)
		self.win.set_app_paintable	(True)
		self.win.connect			('expose-event', self.expose)

		self.win.add_events			( gdk.BUTTON_PRESS_MASK )
		self.win.connect			('button-press-event', self.clicked)

		self.win.add_events			( gdk.KEY_PRESS_MASK )							##
		self.win.connect			('key-press-event', self.keypressed)			##
		
		self.win.set_colormap		(self.win.get_screen().get_rgba_colormap())		#Set Alpha Screen

		self.win.set_keep_above(int(self.config.get("StartPosition","ontop")))		##always on top
		ontop = int(self.config.get("StartPosition","ontop"))

		self.win.show_all()
		gobject.timeout_add 		(2000, self.check_new_song, self.win)

		
		self.set_player_control_callbacks()											#Set button callbacks
		

		
		gtk.main()
	
		return True

if __name__ == '__main__':

	#TRANSLATIONS
	print config.prefix+'/share/locale/' 
	gettext.bindtextdomain('covergloobus', config.prefix+'/share/locale/')			##TODO GET IT FROM CONFIG
	gettext.textdomain('covergloobus')
	_ = gettext.gettext

	g = colors()
	try:
		sys.argv[1] == '--debug'
		g.set_debug(True)	
	except:
		g.set_debug(False)
    	
	c = CoverGloobus()
	sys.exit(c.main())  

