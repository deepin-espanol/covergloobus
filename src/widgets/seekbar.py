#!/usr/bin/env python

import gtk
import gobject

from widgets.image import Image

class Seekbar(gtk.EventBox):
    length = 0
    time = 0
    size = None

    def __init__(self, size, back, top):
        super(Seekbar, self).__init__()
        self.size = size
        self.set_visible_window(False)
        self.back = Image(size, back)
        self.top = Image(size, top)
        self.set_size_request(self.size.width, self.size.height)

    def set_length(self, time):
        self.length = time

    def set_time(self, time):
        self.time = time
        self.queue_draw()

    def do_expose_event(self, event):
        cr = self.window.cairo_create()
        width = float(self.size.width) / 100.0
        width *= float(self.time) / (float(self.length) / 100.0)
        self.back.draw(cr)
        self.top.set_crop(0,0, int(width), self.size.height)
        self.top.draw(cr)

    def resize(self, percent):
        self.size.resize(percent)
        self.set_size_request(self.size.width, self.size.height)
        self.back.resize(percent)
        self.top.resize(percent)

gobject.type_register(Seekbar)
