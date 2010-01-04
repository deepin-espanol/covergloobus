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
	entry6 = None			#On top checkbox
	entry8 = None			#Tabs combo box
	entry9 = None			#Amazon checkbox
	entry10 = None			#Docky checkbox
	entry11 = None			#Stick to Desktop checkbox
	check_status_icon = None
	image = None			#Image to show theme screenshot

	def __init__(self):
		global config
		config = common.config_load()
		self.themes = common.get_themes()
		current_theme = common.Theme(config.get("Theme","name"), 
			config.get("Theme","path").format(prefix=abspath))
		c.debug('Current theme: ' + current_theme.path)

		container1 = gtk.HBox(True,5)
		container2 = gtk.HBox(True,5)
		container3 = gtk.HBox(True,5)
		container4 = gtk.HBox(True,5)
		container5 = gtk.HBox(True,5)
		container6 = gtk.HBox(True,5)
		container7 = gtk.HBox(True,5) 
		container8 = gtk.HBox(True,5) 
		container9 = gtk.HBox(True,5)
		imagecontainer = gtk.HBox(True,5) 
		self.image = gtk.Image()

		general_container = gtk.VBox(False,5)

		#================= X START POS ================= #
		label1 = gtk.Label(_("Start Position x:"))
		self.entry1 = gtk.Entry(5)
		self.entry1.set_text(config.get('StartPosition','x') )
		self.entry1.set_width_chars(5)
		container1.add(label1)
		container1.add(self.entry1)

		#================= Y START POS ================= #
		label2 = gtk.Label(_("Start Position y:"))
		self.entry2 = gtk.Entry(5)
		self.entry2.set_text(config.get('StartPosition','y') )
		self.entry2.set_width_chars(5)
		container2.add(label2)
		container2.add(self.entry2)

		#=================== THEME ================== #
		label3 = gtk.Label(_("Theme:"))
		self.entry3 = gtk.combo_box_new_text()
		for theme in self.themes:
			self.entry3.append_text(theme.name)
			if theme.path == current_theme.path:
				self.entry3.set_active(self.themes.index(theme))
				c.debug("Active: " + theme.name)
			
		container3.add(label3)
		container3.add(self.entry3)
		# theme screenshot:
		self.change(self)
		self.entry3.connect('changed',self.change)	#Process changed signal
		imagecontainer.add(self.image)
		
		#=================== PLAYER ================== #
		label4 = gtk.Label(_("Player:"))
		self.entry4 = gtk.combo_box_new_text()
		for i in range(len(get_player_names())):
			self.entry4.append_text(get_player_names()[i])
			if get_player_names()[i] == config.get("Player","name"):
				self.entry4.set_active(i)
				c.debug("Active:" + get_player_names()[i])

		container4.add(label4)
		container4.add(self.entry4)

		#=================== LYRICS ================== #
		label5 = gtk.Label(_("Lyric Engine:"))
		self.entry5 = gtk.combo_box_new_text()
		for i in range(len(get_lyrics_names())):
			self.entry5.append_text(get_lyrics_names()[i])
			if get_lyrics_names()[i] == config.get("Lyrics","name"):
				self.entry5.set_active(i)
				c.debug("Active:" + get_lyrics_names()[i])

		container5.add(label5)
		container5.add(self.entry5)
		
		#=================== TABS ================== #
		label6 = gtk.Label("Tab Engine:")
		self.entry6 = gtk.combo_box_new_text()
		for i in range(len(get_tabs_names())):
			self.entry6.append_text(get_tabs_names()[i])
			if get_tabs_names()[i] == config.get("Tabs","name"):
				self.entry6.set_active(i)
				c.debug("Active:" + get_tabs_names()[i])

		container6.add(label6)
		container6.add(self.entry6)		
		
		#=============== ALLWAYS ON TOP ================== #
		self.entry7 = gtk.CheckButton(label=_("Always on top"), use_underline=False)  
		c.debug("On Top:" + str(bool(config.get("StartPosition","ontop"))))
		self.entry7.set_active(int(config.get("StartPosition","ontop")))

		container7.add(self.entry7)		
		
		#=============== ENABLE AMAZON ================== #
		self.entry9 = gtk.CheckButton(label=_("Enable Amazon Covers"), use_underline=False)  
		c.debug("Amazon Covers:" + str(bool(config.get("AmazonCovers","value"))))
		self.entry9.set_active(int(config.get("AmazonCovers","value")))

		container9.add(self.entry9)		

		#=============== ENABLE DOCKY ================== #
		self.entry10 = gtk.CheckButton(label=_("Enable Covers on Docky"), use_underline=False)  
		c.debug("Docky:" + str(bool(config.get("Docky","value"))))
		self.entry10.set_active(int(config.get("Docky","value")))
		
		#============= STICK TO DESKTOP ================ #
		self.entry11 = gtk.CheckButton(label=_("Stick to Desktop"), use_underline=False)  
		c.debug("Stick to desktop:" + str(bool(config.get("DesktopStick","value"))))
		self.entry11.set_active(int(config.get("DesktopStick","value")))
		
		#============= SHOW STATUS ICON ================ #
		self.check_status_icon = gtk.CheckButton(label=_("Show Status Icon"), use_underline=False)  
		c.debug("Show status icon:" + str(bool(config.get("StatusIcon","value"))))
		self.check_status_icon.set_active(config.getint("StatusIcon","value"))

		#=================== BUTTONS  ===================== #
		ok_button = gtk.Button(_("Save"))
		cancel_button = gtk.Button(_("Cancel"))

		container8.add(cancel_button)			
		container8.add(ok_button)				
		cancel_button.connect('clicked', gtk.main_quit)
		ok_button.connect('clicked', self.save_conf)

		#============ GENERAL CONTAINER ================== #
		general_container.add(container1)
		general_container.add(container2)
		general_container.add(container3)
		general_container.add(imagecontainer)
		general_container.add(container4)
		general_container.add(container5)
		general_container.add(container6) 		
		general_container.add(container7)
		general_container.add(container9)	#Amazon Covers
		general_container.add(self.entry10)	#Docky
		general_container.add(self.entry11)	#Stick to Desktop
		general_container.add(self.check_status_icon)
		general_container.add(container8)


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
		c.debug("Ontop:" + str(int(self.entry7.get_active())))
		c.debug("Amazon Covers:" + str(int(self.entry9.get_active())))
		c.debug("Docky:" + str(int(self.entry10.get_active())))
		c.debug("Stick to desktop:" + str(int(self.entry11.get_active())))
		
		config.set('StartPosition', 'x', self.entry1.get_text())
		config.set('StartPosition', 'y', self.entry2.get_text())
		config.set('StartPosition', 'ontop', str(int(self.entry7.get_active())))
		config.set('Theme', 'name', self.themes[self.entry3.get_active()].name)
		config.set('Theme', 'path', self.themes[self.entry3.get_active()].path)
		config.set('Player', 'name', self.entry4.get_active_text())		
		config.set('Lyrics', 'name', self.entry5.get_active_text())
		config.set('Tabs', 'name', self.entry6.get_active_text())
		config.set('AmazonCovers', 'value', str(int(self.entry9.get_active())))		#Amazon Covers
		config.set('Docky', 'value', str(int(self.entry10.get_active())))			#Docky
		config.set('DesktopStick', 'value', str(int(self.entry11.get_active())))	#Stick to Desktop
		config.set('StatusIcon', 'value', str(int(self.check_status_icon.get_active())))

		common.config_save(config)
		
		try:
			#os.kill(int(pid),signal.SIGKILL);
			#os.system("python "+ abspath + "/covergloobus.py &")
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



