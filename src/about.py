#!/usr/bin/env python

import pygtk
pygtk.require('2.0')
import gtk
import gettext

_ = gettext.gettext

class about:

	def create(self):
		win = gtk.Window()   
		win.set_title(_("About"))
		win.set_default_size(250, 300)				#All desktops
		win.show_all()
