#!/usr/bin/env python

import pygtk
pygtk.require('2.0')
import gtk
import gettext
import config
import pango

_ = gettext.gettext

class about:

	def create(self):
		win = gtk.Window()   
		win.set_title(_("About"))
		#win.set_default_size(250, 300)				#All desktops

		font_desc = pango.FontDescription()

		package		= gtk.Label("CoverGloobus")
		version		= gtk.Label(config.VERSION + " - RevNo: " + config.BZRNO)
		description = gtk.Label(_("CoverGloobus. See what you're listening to\n from another point of view"))
		copyright 	= gtk.Label("Copyright (C) 2010. Gloobus Developers")
		credits		= gtk.Button(_("Credits"))
		close		= gtk.Button(_("Close"))

		font_desc.set_size		(16*pango.SCALE)
		font_desc.set_weight	(pango.WEIGHT_BOLD)
		package.modify_font(font_desc)

		vbox 		= gtk.VBox(True)
		hbox		= gtk.HBox(True)

		hbox.add(credits)
		hbox.add(close)

		vbox.add(package)
		vbox.add(version)
		vbox.add(description)
		vbox.add(copyright)
		vbox.add(hbox)

		win.add(vbox)
		
		win.show_all()

	def create_credits(self):
		win = gtk.Window()   
		win.set_title(_("Credits"))
		#win.set_default_size(250, 300)				#All desktops

	def create2(self):
		dialog = gtk.AboutDialog()
		dialog.set_logo_icon_name("covergloobus")
		dialog.set_name("CoverGloobus")
		dialog.set_comments(_("CoverGloobus. See what you're listening to\n from another point of view"))
		dialog.set_copyright("Copyright (C) 2010. Gloobus Developers")
		dialog.set_version(config.VERSION)
		dialog.set_website_label("http://www.gloobus.net")
		dialog.set_website("http://www.gloobus.net")

		dialog.set_authors(["Jordi Puigdellivol <guitarboy000@gmail.com",
						   "Jaap"])
		dialog.show_all()

		
