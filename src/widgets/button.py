import cairo
import gobject
import gtk
import os
import sys

from widgets.image import Image

class PlayerButton(gtk.EventBox):
    def __init__(self,size,normal,hover=None,pressed=None):
        super(PlayerButton,self).__init__()
        self.set_visible_window(False)

        self.size = size
        self.normal = None
        self.hover = None
        self.pressed = None
        self.current = None

        if normal and os.path.exists(normal):
            self.normal = Image(size, normal)
        else:
            c.error('UI: player button error: normal not found >> ' + normal)
            sys.exit(1)
        self.current = self.normal

        if hover and os.path.exists(hover):
            self.hover = Image(size, hover)

        if pressed and os.path.exists(pressed):
            self.pressed = Image(size, pressed)

        self.set_size_request(self.size.width, self.size.height)

    def do_expose_event(self, event):
        cr = self.window.cairo_create()
        self.current.draw(cr)

    def do_button_press_event(self, event):
        if event.button == 1 and self.pressed:
            self.current = self.pressed
            self.queue_draw()
        return True

    def do_button_release_event(self, event):
        if event.button == 1 and self.pressed:
            self.current = self.normal
            self.queue_draw()
        return True

    def do_enter_notify_event(self, event):
        if self.hover:
            self.current = self.hover
            self.queue_draw()
        return True

    def do_leave_notify_event(self, event):
        if self.hover:
            self.current = self.normal
            self.queue_draw()
        return True

    def resize(self, percent):
        self.size.resize(percent)
        self.set_size_request(self.size.width, self.size.height)
        for e in (self.normal, self.hover, self.pressed):
            if e: e.resize(percent, False)

class PlayButton(PlayerButton):
    def __init__(self, size, normal, hover=None,pressed=None,
            pause=None, pause_hover=None, pause_pressed=None):
        super(PlayButton,self).__init__(size, normal, hover, pressed)

        self.imgs = [
            self.normal,
            self.hover,
            self.pressed,
            None,
            None,
            None
        ]
        if pause and os.path.exists(pause):
            self.imgs[3] = Image(self.size, pause)

        if pause_hover and os.path.exists(pause_hover):
            self.imgs[4] = Image(self.size, pause_hover)

        if pause_pressed and os.path.exists(pause_pressed):
            self.imgs[5] = Image(self.size, pause_pressed)

    def set_playing(self, state):
        if self.imgs[3]:
            if state:
                self.normal, self.hover, self.pressed = self.imgs[3:]
            else:
                self.normal, self.hover, self.pressed = self.imgs[:3]
            self.current = self.normal
            self.queue_draw()

    def resize(self, percent):
        self.size.resize(percent)
        self.set_size_request(self.size.width, self.size.height)
        for e in self.imgs:
            if e: e.resize(percent, False)


gobject.type_register(PlayButton)
gobject.type_register(PlayerButton)
