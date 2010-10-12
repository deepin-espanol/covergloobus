#!/usr/bin/env python

import gtk
import gobject

from widgets.image import Image

class Seekbar(gtk.EventBox):
    length = 0
    time = 0
    size = None
    pressed = False
    pressed_time = 0.0
    fixed = None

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

    def do_button_press_event(self, event):
        if event.button == 1:
            self.pressed = True
        return True

    def do_button_release_event(self, event):
        if event.button == 1:
            self.pressed = False
        return True

    def do_enter_notify_event(self, event):
        if self.pressed:
            pass
        return True

    def do_leave_notify_event(self, event):
        if self.pressed:
            self.pressed_time = 0.0
        return True

    def resize(self, percent):
        self.size.resize(percent)
        self.set_size_request(self.size.width, self.size.height)
        self.back.resize(percent)
        self.top.resize(percent)

gobject.type_register(Seekbar)

# ============================================================================ #

class AbstractSlider(gtk.EventBox):
    __gsignals__ = {
        'value-changed' : (gobject.SIGNAL_RUN_LAST,
                           gobject.TYPE_NONE, (int,)),
    }
    _val = 0
    _max = 1
    _background = None
    _progress = None
    _thumb = None
    _fixed = None

    size = None

    def __init__(self, size):
        super(AbstractSlider, self).__init__()
        self.set_visible_window(False)
        self.size = size
        self.set_size_request(size.width, size.height)
        self._fixed = gtk.Fixed()
        self.add(self._fixed)

    def set_max(self, m):
        if m > 1:
            self._max = float(m)
            self._val = 0.0
            self.queue_draw()
        else:
            self._max = 1

    def set_value(self, val):
        if 0 <= val <= self._max:
            self._val = float(val)
        elif val < 0:
            self._val = 0
        else:
            self._val = self._max
        self.queue_draw()
        self.move_thumb()

    def set_background(self, path):
        self._background = Image(self.size, path)

    def set_progress(self, path):
        self._progress = Image(self.size, path)

    def set_thumb(self, thumb):
        if self._thumb:
            self._thumb.destroy()
        self._thumb = thumb
        self._fixed.put(thumb,0,0)
        self.move_thumb()

    def resize(self, percent):
        self.size.resize(percent)
        self.set_size_request(self.size.width, self.size.height)
        for obj in (self._background, self._progress, self._thumb):
            if obj:
                obj.resize(percent)

    def do_button_press_event(self, event):
        return True

    def do_expose_event(self, event):
        raise NotImplementedError

    def do_button_release_event(self, event):
        raise NotImplementedError

    def move_thumb(self):
        raise NotImplementedError

class HSlider(AbstractSlider):
    def do_expose_event(self, event):
        cr = self.window.cairo_create()
        width = int(self._val * (float(self.size.width) / self._max))
        if self._background:
            self._background.draw(cr)
        if self._progress:
            self._progress.set_crop(0,0, width, self.size.height)
            self._progress.draw(cr)
        #if self._slider:
        #    x = self.size.x+width - (self._slider.size.width/2)
        #    self._slider.draw(cr, x=x)

    def do_button_release_event(self, event):
        if event.button == 1:
            if 0 <= event.x <= self.size.width:
                val = float(event.x) / (float(self.size.width) / self._max)
                self.emit('value-changed', val)
        return True

    def move_thumb(self):
        if self._thumb:
            width = int(self._val * (float(self.size.width) / self._max))
            x = width - (self._thumb.size.width/2)
            self._fixed.move(self._thumb, x, 0)

gobject.type_register(HSlider)

class VSlider(AbstractSlider):
    def do_expose_event(self, event):
        cr = self.window.cairo_create()
        height = int(self._val * (float(self.size.height) / self._max))
        if self._background:
            self._background.draw(cr)
        if self._progress:
            self._progress.set_crop(0, self.size.height - height,
                                    self.size.width, height)
            self._progress.draw(cr)
        if self._slider:
            y = self.size.y + self.size.height - height
            y -= (self._slider.size.height/2)
            self._slider.draw(cr, y=y)

    def do_button_release_event(self, event):
        if event.button == 1:
            if 0 <= event.y <= self.size.height:
                val = float(self.size.height-event.x) / (
                    float(self.size.height) / self._max)
                self.emit('value-changed', val)
        return True

gobject.type_register(VSlider)
