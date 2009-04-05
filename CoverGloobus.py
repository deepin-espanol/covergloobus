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

from ui import *

#print os.path.abspath(os.path.dirname(sys.argv[0]))

from GenericPlayer import *
#sys.path.append(os.path.abspath(sys.argv[0]) + "/Players")
#sys.path.append(os.path.abspath(sys.argv[0]) + "/Lyrics")
sys.path.append(os.path.abspath(os.path.dirname(sys.argv[0])) + "/Players")
sys.path.append(os.path.abspath(os.path.dirname(sys.argv[0])) + "/Lyrics")
from Songbird import *
from Banshee import *
from lyrics import *



if gtk.pygtk_version < (2,10,0):
    print "PyGtk 2.10.0 or later required"
    raise SystemExit


#Yeah, globals. Warning: this code is messy
supports_alpha = False
win = None


config = ConfigParser.RawConfigParser()
config.read(os.path.abspath(os.path.dirname(sys.argv[0])) + '/CoverGloobus.cfg')



UIManager = UI()  
UIManager.load_xml(os.path.abspath(os.path.dirname(sys.argv[0])) +"/Themes/"+ config.get("Theme","name") + "/skin.xml")   

DBUS_NAME = "org.freedesktop.DBus"
DBUS_OBJECT = "/org/freedesktop/DBus"

session_bus = None
session_bus = dbus.SessionBus()
dbus_object = session_bus.get_object(DBUS_NAME, DBUS_OBJECT)
dbus_iface = dbus.Interface(dbus_object, DBUS_NAME)
#print dbus_iface.ListNames()


#print "player = " +  config.get("Player","name") + "Player()"
exec "player = " + config.get("Player","name") + "Player()"			#Create Song Class Global Variable

if player.is_active(dbus_iface):
	player.active = True
	player.connect()
else:
	print "Player not started"

# ===================================== CLICKED ===================================== #
## 
## @param widget Main Application window
## @param event Clicked Event
## @return None
##
## This function starts a draw when the window is clicked
def clicked(widget, event):
    if event.button == 2:
        l = Lyrics()
        lrc =  l.get_song2(player.get_artist(), player.get_title())
        #lrc =  l.get_song("useless id","state of fear")
        l.create_window()
        if lrc:
            print "The song has " + str(lrc.count("\n")) + " lines "
        else:
            print "Song not found"   
    else:
        win.begin_move_drag(event.button, int(event.x_root), int(event.y_root), event.time)

# ===================================== EXPOSE ===================================== #
## 
## @param widget Main Application window
## @param event Expose Event
## @return None
##
## This function draws the theme
## It draws a black background then, gets the new information and finally draws each item in the theme config file
## 
def expose(widget, event):
    global supports_alpha

    (width, height) = widget.get_size()			 	#Get window size
    cr = widget.window.cairo_create()				#Get a cairo context
    
   
    cr.set_source_rgba(1.0, 1.0, 1.0, 0.0)		#Make the window transparent
    cr.set_operator(cairo.OPERATOR_SOURCE)	#Make the window transparent
    cr.paint()													#Make the window transparent
    cr.set_operator(cairo.OPERATOR_OVER);

    #draw_nice_background(cr,width,height)	 	#Draw the nice background
  
    try:
        UIManager.titlename_item.set_text(player.get_title())
        UIManager.albumname_item.set_text(player.get_album())
        UIManager.artistname_item.set_text(player.get_artist())
        UIManager.rating_item.set_rating(player.get_rating())

    except:
    	print "There's been some error"
    	
    for i in UIManager.items[:]:						#Draw each interface item
        i.draw(cr)
	
    return False

# ===================================== EXPOSE ===================================== #
## 
## @param cr Cairo context
## @param w width of the rectangle to draw
## @param h height of the rectangle to draw
## @return None
##
## This function draws a nice semiblack background using cairo, this function is very useful to see the dimensions
## of the window when creating a theme
##
def draw_nice_background(cr,w,h):
    x = 0
    y = 0
    r = 15
	
    cr.set_operator(cairo.OPERATOR_OVER);
    cr.set_source_rgba (0, 0, 0, 0.8);			# Background opacity
		
    cr.move_to	( x+r,y )                     	# Move to A
    cr.line_to	( x+w-r,y )                    	# Straight line to B
    cr.curve_to	( x+w-r,y,x+w,y,x+w,y+r )	# Curve to C
    cr.line_to	( x+w,y+h-r )                	# Move to D
    cr.curve_to	( x+w,y+h-r,x+w,y+h,x+w-r,y+h )	# Curve to E
    cr.line_to	( x+r,y+h )                  	# Line to F
    cr.curve_to	( x+r,y+h,x,y+h,x,y+h-r )   # Curve to G
    cr.line_to	( x,y+r )                      	# Line to H
    cr.curve_to	( x,y+r,x,y,x+r,y)      	# Curve to G
    cr.fill		( )    

    
# ===================================== IF THE SONG CHANGED, UPDATE SCREEN ======= #
## @param win The Gtk window widget so the redraw can be launched
## @return Allways true, since is a gtk timeout, if a false is returned the timeout function is not called anymore
##
## This function is called every <b>2 seconds</b>, firsts checks if player is active,
## Then checks the status and if it is playing then will it will launch a screen redraw
## The redraw function will get the new information
##
def check_new_song(win):
	if player.is_active(dbus_iface):
		if not player.active: 
			print "Player Active"
			player.active = True
			player.connect()
			
    	if player.get_title() != player.last_song:
        	player.last_song = player.get_title()
        	UIManager.albumcover_item.set_image(player.get_cover_path())				
       
        	win.window.invalidate_rect((0,0,UIManager.get_width(),UIManager.get_height()),False) 	#Redraw Window
      
        	print "Song Changed: " + player.last_song
        	
	if not player.is_active(dbus_iface) and player.active:
		print "Player Stopped" 
		player.active = False
		
		
	return True



# ===================================== MAIN ===================================== #
## Main function
## It creates the window depending on the config file and then runs the main gtk bucle 
## It creates a timeout of 2 seconds to call <b>check_new_song</b> function
def main(args):
    global win

    #LOAD SKIN XML (UI ITEMS)

    win = gtk.Window()   
    win.set_title('CoverGloobus')

    win.set_default_size(UIManager.get_width(), UIManager.get_height())			#Window Size
    win.move (int(config.get("StartPosition","x")),int(config.get("StartPosition","y")))			#Start position
    win.stick()																	#All desktops
    #win.set_keep_below(True)													#Keep the window below the others
    win.set_decorated(False)													#No Decoration
    win.set_property("skip-taskbar-hint", True)									#No Deskbar Entry

    win.connect('delete-event', gtk.main_quit)
    win.set_app_paintable(True)
    win.connect('expose-event',	  expose)

    win.add_events(gdk.BUTTON_PRESS_MASK)
    win.connect('button-press-event', clicked)
    
    win.set_colormap( win.get_screen().get_rgba_colormap())						#Set Alpha Screen

    win.show_all()
    gobject.timeout_add (2000, check_new_song, win)
    
    print os.path
        
        
    gtk.main()
    
    
	
    return True

if __name__ == '__main__':
    sys.exit(main(sys.argv))    

