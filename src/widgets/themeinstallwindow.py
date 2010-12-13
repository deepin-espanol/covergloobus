# Copyright (C) 2009-2010 Gloobus Developers
#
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

import gtk
import tarfile

from threading import Thread

from common import _
from common import c

class ThemeInstallWindow(gtk.Window):
    
    themename = None
    author = None
    thumbnail = None

    def __init__(self):
        gtk.Window.__init__(self)
        
        self.set_size_request(300,200)
        self.make_controls()
        self.connect('destroy', lambda w: self.destroy())
        self.show_all()
        
        self.set_title("Covergloobus Theme Installer")
        
    def make_controls(self):
        """
        	Create buttons and the like
        """
        vbox = gtk.VBox()
        
        fh = gtk.HBox()
        fl = gtk.Label("Select theme file")
        fh.pack_start(fl,False,False,2)
        
        fc = gtk.FileChooserButton("Select a file")
        fc.connect("file-set", lambda w: self.on_file_set(w.get_filename()))
        fh.add(fc)
        
        self.il = gtk.Label("No preview image found\nNo theme information found")
        
        bb = gtk.HBox()
        ob = gtk.Button(stock=gtk.STOCK_OK)
        ob.connect('clicked', self.on_clicked_ok)
        ob.set_size_request(100,25)
        bb.pack_end(ob,False,False,5)
        
        cb = gtk.Button(stock=gtk.STOCK_CANCEL)
        cb.connect('clicked', lambda w: self.destroy())
        cb.set_size_request(100,25)
        bb.pack_end(cb,False,False,5)
            
        vbox.pack_start(fh,False,False,0)
        vbox.pack_start(self.il,True,False,0)
        vbox.pack_start(bb,False,False,0)
        self.add(vbox)
        
        
    def get_information(self, f):
        """
        	Get author information from .tar.gz
        	and put in tmp folder
        """
        self.il.set_label("Selected a file")
        #TODO
        
    def get_thumbnail(self, f):
        """
        	Get thumbnail from the .tar.gz file
        	and put in tmp folder
        """
        #try:
        c.debug("THEMEINSTALL: Trying to extract thumbnail from tar.gz file")
        #TODO: when files are in a dir, get name of that dir
        try:
            return f.extract("screenshot.png", "/tmp")
        except:
            return f.extract("Vinyl/screenshot.png", "/tmp")	       
        #except:
        #    c.error("THEMEINSTALL: Failed extracting thubmnail")
            
    def extract_theme(self, f):
        """
        	Extract theme to final destination
        """
        pass
            
    def open_file(self, name):
        """
        	Open a specified file and return the object
        	Returns the tar object or False
        """
        try:
        	return tarfile.open(name)
       	except:
       	    return False
            
    def on_file_set(self, name):
        """
        	Gets called when filename is changed
        	Execute get_thumbnail and get_information
        	and put that in the labels
        """
        f = self.open_file(name)
        
        if f == False:
            #TODO: make error dialog popup
            c.error("THEMEINSTALL: Can't read this file: "+name)
            return False
        #elif not f.is_tarfile():
        #    c.error("THEMEINSTALL: Can't read this file: "+name)
        #    return False
            
        self.get_thumbnail(f)
        self.get_information(f)
        
    def on_clicked_ok(self, widget):
        """
        	Gets called when ok button is clicked
        	Actually installs the theme
        """
        #try:
       	#self.extract_theme(widget.get_filename())
        self.destroy()
        c.debug("Installed new theme")
        #except:
        #    c.error("THEMEINSTALL: Couldn't extract this file!")
