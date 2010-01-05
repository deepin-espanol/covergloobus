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



import ConfigParser
import os
import sys
import glob
import gtk
import signal
from colors import *
import gettext
import config
import common

# =============== GET LYRYCS ENGINES =======#
def get_lyrics_names():

	path = abspath + '/lyrics/'
	lyrics = []
	for infile in glob.glob( os.path.join(path, '*.py') ):
		#print "current file is: " + infile[len(abspath)+8:]
		if infile[len(abspath)+8:]!="lyrics.py":
			lyrics.append(infile[len(abspath)+8:-3])
	return lyrics	

# =============== GET TABS ENGINES =========#
def get_tabs_names():

	path = abspath + '/tabs/'
	tabs = []
	for infile in glob.glob( os.path.join(path, '*.py') ):
		#print "current file is: " + infile[len(abspath)+6:]
		if infile[len(abspath)+6:]!="tabs.py":
			tabs.append(infile[len(abspath)+6:-3])
	return tabs

# =============== GET PLAYERS ==============#
def get_player_names():
	path = abspath +'/players/'
	players = []

	for infile in glob.glob( os.path.join(path, '*.py') ):
		#print "current file is: " + infile
		players.append(infile[len(abspath)+9:-3])
	return players

# ================== MAIN ================#
class GUI:

	entry1 = None			#X start position
	entry2 = None			#Y start position
	entry3 = None			#Themes combo box
	entry4 = None			#Player combo box
	entry5 = None			#Lyric combo box
	check_ontop = None			#On top checkbox
	entry8 = None			#Tabs combo box
	check_amazon = None			#Amazon checkbox
	check_docky = None			#Docky checkbox
	check_stick = None			#Stick to Desktop checkbox
	check_status_icon = None
	check_background = None
	image = None			#Image to show theme screenshot

	def __init__(self):
		global config
		config = common.config_load()
		self.themes = common.get_themes()
		current_theme = common.Theme(config.get("Theme","name"), 
			config.get("Theme","path"))
		c.debug('Current theme: ' + current_theme.path)

		#================= X START POS ================= #
		box_pos_x = gtk.HBox(True,5)
		label1 = gtk.Label(_("Start Position x:"))
		self.entry1 = gtk.Entry(5)
		self.entry1.set_text(config.get('StartPosition','x') )
		self.entry1.set_width_chars(5)
		box_pos_x.add(label1)
		box_pos_x.add(self.entry1)

		#================= Y START POS ================= #
		box_pos_y = gtk.HBox(True,5)
		label2 = gtk.Label(_("Start Position y:"))
		self.entry2 = gtk.Entry(5)
		self.entry2.set_text(config.get('StartPosition','y') )
		self.entry2.set_width_chars(5)
		box_pos_y.add(label2)
		box_pos_y.add(self.entry2)

		#=================== THEME ================== #
		box_theme = gtk.HBox(True,5)
		label3 = gtk.Label(_("Theme:"))
		self.entry3 = gtk.combo_box_new_text()
		for theme in self.themes:
			self.entry3.append_text(theme.name)
			if theme.path == current_theme.path:
				self.entry3.set_active(self.themes.index(theme))
				c.debug("Active: " + theme.name)
			
		box_theme.add(label3)
		box_theme.add(self.entry3)
		#=================== SCREENSHOT ================== #
		box_image = gtk.HBox(True,5)
		self.image = gtk.Image()
		self.change(self)
		self.entry3.connect('changed',self.change)	#Process changed signal
		box_image.add(self.image)
		
		#=================== PLAYER ================== #
		box_player = gtk.HBox(True,5)
		label4 = gtk.Label(_("Player:"))
		self.entry4 = gtk.combo_box_new_text()
		for i in range(len(get_player_names())):
			self.entry4.append_text(get_player_names()[i])
			if get_player_names()[i] == config.get("Player","name"):
				self.entry4.set_active(i)
				c.debug("Active:" + get_player_names()[i])

		box_player.add(label4)
		box_player.add(self.entry4)

		#=================== LYRICS ================== #
		box_lyrics = gtk.HBox(True,5)
		label5 = gtk.Label(_("Lyric Engine:"))
		self.entry5 = gtk.combo_box_new_text()
		for i in range(len(get_lyrics_names())):
			self.entry5.append_text(get_lyrics_names()[i])
			if get_lyrics_names()[i] == config.get("Lyrics","name"):
				self.entry5.set_active(i)
				c.debug("Active:" + get_lyrics_names()[i])

		box_lyrics.add(label5)
		box_lyrics.add(self.entry5)
		
		#=================== TABS ================== #
		box_tabs = gtk.HBox(True,5)
		label6 = gtk.Label("Tab Engine:")
		self.entry6 = gtk.combo_box_new_text()
		for i in range(len(get_tabs_names())):
			self.entry6.append_text(get_tabs_names()[i])
			if get_tabs_names()[i] == config.get("Tabs","name"):
				self.entry6.set_active(i)
				c.debug("Active:" + get_tabs_names()[i])

		box_tabs.add(label6)
		box_tabs.add(self.entry6)		
		
		#=============== ALLWAYS ON TOP ================== #
		self.check_ontop = gtk.CheckButton(label=_("Always on top"), use_underline=False)  
		c.debug("On Top:" + str(config.getboolean("StartPosition","ontop")))
		self.check_ontop.set_active(config.getboolean("StartPosition","ontop"))		
		
		#=============== ENABLE AMAZON ================== #
		self.check_amazon = gtk.CheckButton(label=_("Enable Amazon Covers"), use_underline=False)
		c.debug("Amazon Covers:" + str(config.getboolean("AmazonCovers","value")))
		self.check_amazon.set_active(config.getboolean("AmazonCovers","value"))

		#=============== ENABLE DOCKY ================== #
		self.check_docky = gtk.CheckButton(label=_("Enable Covers on Docky"), use_underline=False)
		c.debug("Docky:" + str(config.getboolean("Docky","value")))
		self.check_docky.set_active(config.getboolean("Docky","value"))
		
		#============= STICK TO DESKTOP ================ #
		self.check_stick = gtk.CheckButton(label=_("Stick to Desktop"), use_underline=False)
		c.debug("Stick to desktop:" + str(config.getboolean("DesktopStick","value")))
		self.check_stick.set_active(config.getboolean("DesktopStick","value"))
		
		#============= SHOW STATUS ICON ================ #
		self.check_status_icon = gtk.CheckButton(label=_("Show Status Icon"), use_underline=False)  
		c.debug("Show status icon:" + str(bool(config.get("StatusIcon","value"))))
		self.check_status_icon.set_active(config.getint("StatusIcon","value"))
		
		#============= SHOW BACKGROUND ================= #
		self.check_background = gtk.CheckButton(label=_("Show Background"), use_underline=False)  
		c.debug("Show background:" + str(bool(config.get("Background","show"))))
		self.check_background.set_active(config.getint("Background","show"))
		
		#============== BACKGROUND OPACITY ============== #
		box_background_opacity = gtk.HBox(True,5)
		label_background_opacity = gtk.Label(_("Background opacity:"))
		adjustment = gtk.Adjustment(config.getfloat("Background","opacity"), 0.1, 1, 0.1, 0.1)
		self.spin_background_opacity = gtk.SpinButton(adjustment, 0.1, 1)
		box_background_opacity.add(label_background_opacity)
		box_background_opacity.add(self.spin_background_opacity)

		#=================== BUTTONS  ===================== #
		box_buttons = gtk.HBox(True,5) 
		ok_button = gtk.Button(_("Save"))
		cancel_button = gtk.Button(_("Cancel"))
		box_buttons.add(cancel_button)			
		box_buttons.add(ok_button)				
		cancel_button.connect('clicked', gtk.main_quit)
		ok_button.connect('clicked', self.save_conf)

		#============ GENERAL CONTAINER ================== #
		general_container = gtk.VBox(False,5)
		
		general_container.add(box_pos_x)
		general_container.add(box_pos_y)
		general_container.add(box_theme)
		general_container.add(box_image)
		general_container.add(box_player)
		general_container.add(box_lyrics)
		general_container.add(box_tabs)
		
		box1 = gtk.HBox(True,5)
		box1.add(self.check_ontop)
		box1.add(self.check_stick)
		general_container.add(box1)
		
		box2 = gtk.HBox(True,5)
		box2.add(self.check_amazon)
		box2.add(self.check_docky)
		general_container.add(box2)
		
		box3 = gtk.HBox(True,5)
		box3.add(self.check_status_icon)
		box3.add(self.check_background)
		general_container.add(box3)
		
		general_container.add(box_background_opacity)
		general_container.add(box_buttons)

		win.add(general_container)
		win.show_all()

		
	#=================== SAVE CONFIGURATION ================== #
	def save_conf(self,button):
		c.info(c.color('brown', _('Saving new configuration')))
		c.debug("x:" + self.entry1.get_text())
		c.debug("y:" + self.entry2.get_text())
		c.debug("Theme:" + self.entry3.get_active_text())
		c.debug("Player:" + self.entry4.get_active_text())
		c.debug("Lyrics:" + self.entry5.get_active_text())
		c.debug("Tabs:" + self.entry6.get_active_text())
		c.debug("Ontop:" + str(int(self.check_ontop.get_active())))
		c.debug("Amazon Covers:" + str(int(self.check_amazon.get_active())))
		c.debug("Docky:" + str(int(self.check_docky.get_active())))
		c.debug("Stick to desktop:" + str(int(self.check_stick.get_active())))
		c.debug("Show status icon:" + str(int(self.check_status_icon.get_active())))
		c.debug("Show background:" + str(int(self.check_background.get_active())))
		c.debug("Background opacity:" + str(self.spin_background_opacity.get_value()))
		
		config.set('StartPosition', 'x', self.entry1.get_text())
		config.set('StartPosition', 'y', self.entry2.get_text())
		config.set('StartPosition', 'ontop', str(int(self.check_ontop.get_active())))
		config.set('Theme', 'name', self.themes[self.entry3.get_active()].name)
		config.set('Theme', 'path', self.themes[self.entry3.get_active()].path)
		config.set('Player', 'name', self.entry4.get_active_text())		
		config.set('Lyrics', 'name', self.entry5.get_active_text())
		config.set('Tabs', 'name', self.entry6.get_active_text())
		config.set('AmazonCovers', 'value', str(int(self.check_amazon.get_active())))		#Amazon Covers
		config.set('Docky', 'value', str(int(self.check_docky.get_active())))			#Docky
		config.set('DesktopStick', 'value', str(int(self.check_stick.get_active())))	#Stick to Desktop
		config.set('StatusIcon', 'value', str(int(self.check_status_icon.get_active())))
		config.set('Background', 'show', str(int(self.check_background.get_active())))
		config.set('Background', 'opacity', str(self.spin_background_opacity.get_value()))

		common.config_save(config)
		
		try:
			os.kill(int(pid),signal.SIGUSR1)
			gtk.main_quit()
		except:
			gtk.main_quit()

			
	#=================== LOAD THEME SCREENSHOT =============== #
	def change(self,widget):
		try:
			self.image.set_from_pixbuf(gtk.gdk.pixbuf_new_from_file(
				self.themes[self.entry3.get_active()].path + 
				"/screenshot.png"))
		except:
			self.image.set_from_pixbuf(gtk.gdk.pixbuf_new_from_file(abspath + 
				"/themes/noscreenshot.png"))
		
#=========================================#
#												 MAIN 												#
#=========================================#
global win
global path
global debug

#TRANSLATIONS
gettext.bindtextdomain('covergloobus', config.prefix+'/share/locale/')		##TODO GET IT FROM CONFIG
gettext.textdomain('covergloobus')
_ = gettext.gettext

debug = False
pid = None
c = colors()

abspath = os.path.abspath(os.path.dirname(sys.argv[0])) #Set the current path


#Know the pid to restart covergloobus
try:        
    for i in range(len(sys.argv)):
        if sys.argv[i] == "--debug":
            c.set_debug(True)
            debug=True
        else:
            pid = sys.argv[i]
except:
    if(pid == None):
        c.info(_("Running config in standalone mode"))

c.debug("Prefix: " + config.prefix)
c.debug("Path: "   + abspath)
if(debug):
	c.debug('Installed themes:')
	for theme in common.get_themes():
		print theme, ',',
	print '\n',
	c.debug('Installed players:')
	print get_player_names()
	c.debug('Installed lyrics search engines:')
	print get_lyrics_names()
	c.debug('Installed tabs search engines:')
	print get_tabs_names()

win = gtk.Window()
win.set_title('CoverGloobus Configuration')
win.set_icon_from_file(abspath + '/images/covergloobus.png')
win.connect('delete-event', gtk.main_quit)

gui = GUI()

gtk.main()



