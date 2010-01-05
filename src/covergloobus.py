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
import signal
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

import common

ABS_PATH = os.path.abspath(os.path.dirname(sys.argv[0]))

sys.path.append(ABS_PATH + "/players")
from GenericPlayer import *


sys.path.append(ABS_PATH + "/lyrics")
from lyrics import *


sys.path.append(ABS_PATH + "/tabs")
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
	statusIcon = None
	menu = None
	
	handler_play_id = None
	handler_prev_id = None
	handler_next_id = None
	
	track = common.Track()
	
	def init(self):
		self.disconnect_player_controls()
		self.config = common.config_load()
		self.k_ctrl = False
		self.ontop = self.config.getboolean("StartPosition","ontop")
		#self.player.last_song = None
		self.init_player()
		self.draw_window()
		self.win.set_keep_above(self.ontop)
		self.set_player_control_callbacks()
		self.create_menu()
		self.show_status_icon()
		#self.check_new_song()
		self.check_song()
	
	def init_dbus(self):
		g.debug("Initializing dbus")
		DBUS_NAME = "org.freedesktop.DBus"
		DBUS_OBJECT = "/org/freedesktop/DBus"

		dbus.set_default_main_loop(DBusGMainLoop(set_as_default=True))		#SET Global dbus main loop
		session_bus = None
		session_bus = dbus.SessionBus()
		dbus_object = session_bus.get_object(DBUS_NAME, DBUS_OBJECT)
		self.dbus_iface = dbus.Interface(dbus_object, DBUS_NAME)
		
	def init_player(self):
		p_name = self.config.get("Player","name")
		if self.player == None or p_name != self.player.get_player_name():
			if self.player != None:
				g.debug("Removing old player")
				self.player.disconnect()
			exec "from "+ p_name + " import *"	#Import player
			exec "self.player = " + p_name + "Player()"	#Create the player 
			self.player.set_handler(self.state_handler)
			g.debug("Player loaded: " + p_name)
            
	def draw_window(self):
		theme = self.config.get("Theme","path")
		g.debug("Theme: " + theme)
		if self.win == None or self.UIManager == None or self.UIManager.theme_path != theme:
			if self.win != None:
				g.debug("Removing old window")
				self.win.disconnect(self.win.gloobus_expose_id)
				self.win.destroy()
			if self.UIManager != None:
				del self.UIManager
			g.debug("Drawing window")
			self.win = gtk.Window() 
			#self.win.set_type_hint(gtk.gdk.WINDOW_TYPE_HINT_DOCK)
			self.win.set_property	("skip-taskbar-hint", True)
			self.win.set_property	("skip-pager-hint", True)
			self.win.set_keep_below(True)
			self.win.set_decorated(False)
			self.win.stick()

			self.UIManager = UI(self.win,g)
			if not os.path.exists(theme + "/skin.xml"):
				g.warning(_('Theme not found, setting default theme'))
				g.debug('Theme not found: ' + theme)
				default_conf = common.config_default()
				#theme = default_conf.get("Theme","path",0,{'prefix':ABS_PATH})
				theme = default_conf.get("Theme","path")
				self.config.set('Theme', 'name', default_conf.get('Theme','name'))
				self.config.set('Theme', 'path', theme)
			self.UIManager.load_xml(theme + "/skin.xml")
			g.debug("Theme name: "+ self.config.get("Theme","name"))
			g.debug("Theme path: "+ self.config.get("Theme","path"))
			
			self.win.set_title('CoverGloobus')
			self.win.set_position(gtk.WIN_POS_CENTER)
			self.win.set_default_size(self.UIManager.get_width(), 
				self.UIManager.get_height()) #Window Size

			# If docky, show in taskbar
			if self.config.get("Docky","value") == "1":
				self.dockyManager 		= docky(self, g)
				gobject.timeout_add 	(4000, self.docky_connect)
				self.win.set_property	("skip-taskbar-hint", False)

			#self.win.connect			('delete-event', gtk.main_quit)
			self.win.set_app_paintable	(True)
			self.win.gloobus_expose_id = self.win.connect			('expose-event', self.expose)
			self.win.add_events			( gdk.BUTTON_PRESS_MASK )
			self.win.connect			('button-press-event', self.clicked)
			self.win.add_events			( gdk.KEY_PRESS_MASK )
			self.win.connect			('key-press-event', self.keypressed)
			
			self.win.set_colormap		(self.win.get_screen().get_rgba_colormap()) #Set Alpha Screen
			#self.win.set_keep_above(int(self.config.get("StartPosition","ontop"))) #Always on top
			
			self.win.show_all()
		self.win.move(int(self.config.get("StartPosition","x")),
            self.config.getint("StartPosition","y"))
	
	def show_status_icon(self):
		show = self.config.getboolean("StatusIcon","value")
		g.debug('Showing status icon: ' + str(show))
		if self.statusIcon == None and show:
			self.statusIcon = gtk.status_icon_new_from_file(ABS_PATH + '/images/covergloobus.png')
			self.statusIcon.set_tooltip("CoverGloobus")
			self.statusIcon.connect('popup-menu', self.status_icon_menu)
		elif self.statusIcon != None:
			self.statusIcon.set_visible(show)
	
	def update_config(self):
		save_pos = self.win.get_position()
		self.config.set('StartPosition', 'x', str(save_pos[0]))
		self.config.set('StartPosition', 'y', str(save_pos[1]))
		self.config.set('StartPosition', 'ontop', str(int(self.ontop)))
	
	# ========================= CLICKED ===================================== #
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
				stick = self.config.getboolean("DesktopStick", "value")
				if not stick:
					g.debug("Moving")
					self.win.begin_move_drag(event.button, int(event.x_root), 
                        int(event.y_root), event.time)
				else:
					g.debug("Sticked to desktop, can't move!")

			elif event.button == 3:
					g.debug("Right Button Pressed, Launch menu")
					self.menu.popup(None,None,None,3,event.get_time(),0)
					
		    except UnicodeError: 
				print "Unicode title"
			
		    if not self.ontop:
		    	self.win.set_keep_below(True)
				
	def status_icon_menu(self, icon, button, time):
		g.debug("Status icon right-clicked")
		if button == 3:
			self.menu.popup(None,None,gtk.status_icon_position_menu,3,time,self.statusIcon)

	# ========================= PRESSED ===================================== #
	## 
	## @param widget Main Application window
	## @param event Pressed Event
	## @return None
	##
	## This function mask the key pressed by keyboard
	def keypressed(self, widget, event):
			if event.keyval == 65507:
				g.debug("Keypress: CONTROL")
				self.k_ctrl=True
			if event.keyval == 65307:
				g.debug("Keypress: ESC")
				save_pos = self.win.get_position()
				self.config.set('StartPosition', 'x', str(save_pos[0]))
				self.config.set('StartPosition', 'y', str(save_pos[1]))
				self.config.set('StartPosition', 'ontop', str(int(self.ontop)))
				common.config_save(self.config)
				g.debug("Position saved")
				gtk.main_quit()
			elif event.keyval == 116 or event.keyval == 84:
				#t or T
				g.debug("Keypress: t or T")
				self.ontop=not self.ontop
				self.config.set('StartPosition', 'ontop', str(int(self.ontop)))
				self.win.set_keep_above(self.ontop)
				self.k_ctrl=False

	# ============================= MENU ==================================== #
	## @return None
	##
	## This function creates and shows the menu
	def create_menu(self):
		if self.menu:
			self.menu.destroy()
		self.menu 	= gtk.Menu();
		lyrics 	= gtk.MenuItem(_("Show Lyrics"));
		tabs 	= gtk.MenuItem(_("Show Tabs"));
		config 	= gtk.MenuItem(_("Configure"));
		stick 	= gtk.CheckMenuItem(_("Stick to desktop"));
		ontop 	= gtk.CheckMenuItem(_("Always on top"));
		blog 	= gtk.MenuItem(_("Blog"));
		donate 	= gtk.MenuItem(_("Donate"));
		bug 	= gtk.MenuItem(_("Report a Bug"));
		about 	= gtk.MenuItem(_("About"));
		quit 	= gtk.MenuItem(_("Quit"));

		self.menu.append (lyrics);
		self.menu.append (tabs);
		self.menu.append (config);
		self.menu.append (stick);
		self.menu.append (ontop);
		self.menu.append (blog);
		self.menu.append (donate);
		self.menu.append (bug);
		self.menu.append (about);
		self.menu.append (quit);
        
		stick.set_active(self.config.getboolean("DesktopStick","value"))
		ontop.set_active(self.config.getboolean("StartPosition","ontop"))
        
		lyrics.connect 	('button-press-event', self.menu_option_lyrics);
		tabs.connect 	('button-press-event', self.menu_option_tabs);
		config.connect 	('button-press-event', self.menu_option_config);
		stick.connect   ("activate"          , self.menu_option_stick)
		ontop.connect   ("activate"          , self.menu_option_ontop)
		blog.connect	('button-press-event', self.menu_option_blog);
		donate.connect	('button-press-event', self.menu_option_donate);
		bug.connect		('button-press-event', self.menu_option_bug);
		about.connect	('button-press-event', self.menu_option_about);
		quit.connect	('button-press-event', self.menu_option_quit);

		self.menu.show_all()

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
		self.update_config()
		common.config_save(self.config)
		command = 'python ' + os.path.abspath(os.path.dirname(sys.argv[0])) + '/covergloobus-config.py ' + str(os.getpid())
		if debug:
			command = command + ' --debug'
		command = command + ' &'
		os.system(command);
        
	def menu_option_stick(self,widget):
		if widget.active:
			self.config.set('DesktopStick', 'value', '1')
		else:
			self.config.set('DesktopStick', 'value', '0')
			
	def menu_option_ontop(self,widget):
		self.ontop = bool(widget.active)
		self.config.set('StartPosition', 'ontop', str(int(self.ontop)))
		self.win.set_keep_above(self.ontop)
		if not self.ontop:
			self.win.set_keep_below(True)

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
		self.update_config()
		common.config_save(self.config)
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
	def expose(self,widget, event):
		cr = widget.window.cairo_create()	#Get a cairo context
		cr.set_operator(cairo.OPERATOR_CLEAR)
		cr.paint()
		cr.set_operator(cairo.OPERATOR_OVER)
		
		if self.config.getboolean('Background', 'show'):
			(width, height) = widget.get_size() #Get window size
			self.draw_nice_background(cr,width,height) #Draw the nice background
			
		if self.UIManager.titlename_item:
			self.UIManager.titlename_item.set_text(self.track.title)

		if self.UIManager.albumname_item:
			self.UIManager.albumname_item.set_text(self.track.album)
		
		if self.UIManager.artistname_item:
			self.UIManager.artistname_item.set_text(self.track.artist)

		if self.UIManager.rating_item:
			self.UIManager.rating_item.set_rating(self.track.rating)
			
		for i in self.UIManager.items[:]:	#Draw each interface item
		    i.draw(cr)
		    
		if self.dockyManager:
			self.dockyManager.set_title(self.track.artist, self.track.title)
	
		return False
			
	def old_expose(self, widget, event):
		cr = widget.window.cairo_create()	#Get a cairo context
		cr.set_operator(cairo.OPERATOR_CLEAR)
		cr.paint()
		cr.set_operator(cairo.OPERATOR_OVER)
		
		if self.config.getboolean('Background', 'show'):
			(width, height) = widget.get_size() #Get window size
			self.draw_nice_background(cr,width,height) #Draw the nice background

  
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
			
		for i in self.UIManager.items[:]:	#Draw each interface item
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
		
		alpha = self.config.getfloat('Background', 'opacity')
		cr.set_operator(cairo.OPERATOR_OVER);
		cr.set_source_rgba (0, 0, 0, alpha);			# Background opacity
		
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
	def check_new_song(self):
			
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
			
		return False
		
	def change_song(self):
		if self.track.title != self.player.last_song:
			self.player.last_song = self.track.title
			if self.dockyManager:
				self.dockyManager.set_waiting()
			g.debug("COVER PATH:"+ self.track.cover)
			if self.track.cover == "" or not os.path.exists(self.track.cover):
				g.debug("No cover given")
				if self.config.getboolean("AmazonCovers", "value"):
					g.debug("Try to download cover")
					self.track.cover = WEBServices.amazon_download_cover(self.trac.artist, self.track.album, g)
				else:
					g.debug("No download (in config)")
					self.track.cover = ""
			if self.UIManager.albumcover_item:					
				self.UIManager.albumcover_item.set_image(self.track.cover)
			if self.dockyManager:
				self.dockyManager.connect() #If its still not connected :D
				self.dockyManager.set_cover(self.track.cover)
				self.dockyManager.unset_waiting()
			self.win.window.invalidate_rect((0,0,self.UIManager.get_width(),self.UIManager.get_height()),False)
			g.info(_("Song Changed") + ': ' + self.track.title)
			
	def check_song(self):
		if self.player.is_active(self.dbus_iface):
			if not self.player.active: 
				g.info("Player Active")
				self.player.active = True
				self.player.connect()
			
			title = self.player.get_title()
			if self.track.title != title:
				self.track.title = title
				self.track.cover =  self.player.get_cover_path()
				self.track.artist = self.player.get_artist()
				self.track.album =  self.player.get_album()
				self.track.rating = self.player.get_rating()
				if self.track.rating == '':
					self.track.rating = 0
		else:
			g.debug("Player not started")

		if not self.player.is_active(self.dbus_iface) and self.player.active:
			g.warning("Player Stopped")
			self.player.active = False
			self.player.last_song = ""
			self.track = common.Track()
			self.reset_info()
			self.win.window.invalidate_rect((0,0,self.UIManager.get_width(),self.UIManager.get_height()),False)
		
		self.change_song()
		
		return False

	
	# ===================================== Set Callbacks ======= #
	## This function is called every <b>2 seconds</b>, firsts checks if player is active,
	## Then checks the status and if it is playing then will it will launch a screen redraw
	## The redraw function will get the new information
	##
	def set_player_control_callbacks(self):
		g.debug('Connecting player controls')
		if self.UIManager.playercontrols_item:
			if self.UIManager.playercontrols_item.prev_button:
				self.handler_prev_id = self.UIManager.playercontrols_item.prev_button.connect('button-press-event',self.player.previous)

			if self.UIManager.playercontrols_item.play_pause_button:
				self.handler_play_id = self.UIManager.playercontrols_item.play_pause_button.connect('button-press-event',self.player.play)

			if self.UIManager.playercontrols_item.next_button:
				self.handler_next_id = self.UIManager.playercontrols_item.next_button.connect('button-press-event',self.player.next)
				
	def disconnect_player_controls(self):
		g.debug('Disconnecting player controls')
		if self.handler_prev_id:
			self.UIManager.playercontrols_item.prev_button.disconnect(self.handler_prev_id)
			self.handler_prev_id = None
				
		if self.handler_play_id:
			self.UIManager.playercontrols_item.play_pause_button.disconnect(self.handler_play_id)
			self.handler_play_id = None
				
		if self.handler_next_id:
			self.UIManager.playercontrols_item.next_button.disconnect(self.handler_next_id)
			self.handler_next_id = None

	def docky_connect(self):
		self.dockyManager.connect()
		self.dockyManager.create_menu()
		self.dockyManager.bind_signals()
        
	def SIGUSR1_handler(self, signum, frame):
		g.debug('SIGUSR1 catched')
		self.init()
		
	# ===================================== MAIN ===================================== #
	## Main function
	## It creates the window depending on the config file and then runs the main gtk bucle 
	## It creates a timeout of 2 seconds to call <b>check_new_song</b> function
	def main(self):        
		self.init_dbus()
		self.init()
		#gobject.timeout_add(2000, self.check_new_song)
		signal.signal(signal.SIGUSR1, self.SIGUSR1_handler)
		
		gtk.main()
		#try: gtk.main()
		#except KeyboardInterrupt: print 'terminated'
		
	# +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++#
	
	def state_handler(self, state=None, track=None, time=None):
		if state:
			print state
			self.player_state = state
			#todo: something else :D
				
		if track:
			if debug:
				g.debug('Got new track:')
				print track
			self.track = track
			self.change_song()
		
	def player_handler(self, action):
		pass

if __name__ == '__main__':

	#TRANSLATIONS
	gettext.bindtextdomain('covergloobus', config.prefix+'/share/locale/')			##TODO GET IT FROM CONFIG
	gettext.textdomain('covergloobus')
	_ = gettext.gettext

	g = colors()
	debug = False
	for a in sys.argv:
		if a == '--debug':
			debug = True
	g.set_debug(debug)
	
	g.debug(config.prefix+'/share/locale/')
	g.debug(config.sysconfdir)
    	
	c = CoverGloobus()
	sys.exit(c.main())  

