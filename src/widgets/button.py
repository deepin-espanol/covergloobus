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

        self._hovered = False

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
            self._hovered = True
            self.queue_draw()
        return True

    def do_leave_notify_event(self, event):
        if self.hover:
            self.current = self.normal
            self._hovered = False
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

# ============================================================================ #

class Button(gtk.EventBox):
    __gsignals__ = {
        'clicked' : (gobject.SIGNAL_RUN_LAST,
                      gobject.TYPE_NONE, [])
    }

    _normal = None
    _hover = None
    _pressed = None
    _current = None

    _hovered = False

    size = None

    def __init__(self, size):
        super(Button, self).__init__()
        self.set_visible_window(False)
        self.size = size
        self.set_size_request(self.size.width, self.size.height)

    def set_normal(self, path):
        self._normal = Image(self.size, path)
        self._current = self._normal

    def set_hover(self, path):
        self._hover = Image(self.size, path)

    def set_pressed(self, path):
        self._pressed = Image(self.size, path)

    def do_expose_event(self, event):
        cr = self.window.cairo_create()
        if self._current:
            self._current.draw(cr)

    def do_button_press_event(self, event):
        if event.button == 1 and self._pressed:
            self._current = self._pressed
            self.queue_draw()
        return True

    def do_button_release_event(self, event):
        if event.button == 1:
            if self._pressed:
                self._current = self._normal
                self.queue_draw()
            if event.x <= self.size.width and event.y <= self.size.height:
                self.emit('clicked')
        return True

    def do_enter_notify_event(self, event):
        if self._hover:
            self._current = self._hover
            self._hovered = True
            self.queue_draw()
        return True

    def do_leave_notify_event(self, event):
        self._hovered = False
        if self._hover:
            self._current = self._normal
            self.queue_draw()
        return True

    def resize(self, percent):
        self.size.resize(percent)
        self.set_size_request(self.size.width, self.size.height)
        for i in (self._normal, self._hover, self._pressed):
            if i: i.resize(percent, False)

gobject.type_register(Button)

class MultiStateButton(Button):
    def __init__(self, size):
        super(MultiStateButton, self).__init__(size)
        self._states = {}

    def add_state(self, state, normal=None, hover=None, pressed=None):
        if normal:
            normal = Image(self.size, normal)
        if hover:
            hover = Image(self.size, hover)
        if pressed:
            pressed = Image(self.size, pressed)
        self._states[state] = (normal, hover, pressed)
        if len(self._states) == 1:
            self._normal, self._hover, self._pressed = normal, hover, pressed
            self._current = normal

    def set_state(self, state):
        if state in self._states:
            self._normal, self._hover, self._pressed = self._states[state]
            if self._hovered and self._hover:
                self._current = self._hover
            else:
                self._current = self._normal
            self.queue_draw()

gobject.type_register(MultiStateButton)
