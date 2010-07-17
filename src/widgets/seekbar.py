#!/usr/bin/env python

import gtk
import gobject

class Seekbar(gtk.EventBox):
    def __init__(self, ):
        super(Seekbar, self).__init__()
        self.set_visible_window(False)
