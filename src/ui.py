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

import cairo
import gobject
import gtk
import glib
import os.path
import pango
import sys

from xml.dom import minidom

import common

from common import c
from common import _
from common import State

from widgets.button import Button, MultiStateButton
from widgets.image import Image, Cover
from widgets.rating import RatingH, RatingV
from widgets.seekbar import HSlider, VSlider
from widgets.text import Text, Timer
from widgets import Rectangle, Reflection

MIN_SIZE = 50

class CoverGloobusUI(gtk.Window):
    cg = None

    stick = False
    ontop = False

    _pt = False
    _px = 0
    _py = 0

    _images = []
    _widgets = []
    _background = None
    _loaded = False
    _track = False
    _updated = False
    _observers = []

    def __init__(self, cg):
        super(CoverGloobusUI,self).__init__()
        self.cg = cg

        self.set_app_paintable(True)
        self.set_colormap( self.get_screen().get_rgba_colormap())
        self.set_icon_from_file(common.ICON_PATH)
        self.set_keep_below(True)
        super(CoverGloobusUI,self).stick()
        self.set_title('CoverGloobus')
        self.set_size_request(1,1)

        self.set_type_hint(gtk.gdk.WINDOW_TYPE_HINT_DOCK)

        self.move(self.cg.config.getint("Window","x"),
            self.cg.config.getint("Window","y"))

        self.add_events(gtk.gdk.BUTTON_PRESS_MASK)
        self.add_events(gtk.gdk.BUTTON_RELEASE_MASK)
        #self.add_events(gtk.gdk.KEY_PRESS_MASK)
        self.add_events(gtk.gdk.POINTER_MOTION_MASK)

        self.set_property('accept-focus', False)

        self.connect('button-press-event', self.button_press)
        self.connect('button-release-event', self.button_release)
        self.connect('motion-notify-event', self.motion_notify)
        self.connect('expose-event', self.expose_event)

        self.show_all()

    def set_stick(self, stick):
        self.stick = stick

    def set_ontop(self, ontop):
        self.ontop = ontop
        if ontop:
            self.set_keep_above(True)
        else:
            self.set_keep_below(True)

    def button_press(self, widget, event):
        if event.button == 1 and not self.stick:
            self._pt = True
            self._px, self._py = self.get_position()
            self._px = event.x_root - self._px
            self._py = event.y_root - self._py
        return False

    def button_release(self, widget, event):
        if event.button == 1:
            self._pt = False
        return False

    def motion_notify(self, widget, event):
        if self._pt:
            self.move(int(event.x_root-self._px), int(event.y_root-self._py))
        return False

    def init(self, path=None):
        if not path:
            path = self.cg.config.get("Window","theme")
        #if path != self.path:
        if True:
            if not os.path.exists(path + "/skin.xml"):
                c.warning('UI: ' + _('Theme not found'))
                c.debug('UI: Theme not found: ' + path)
                if not self._loaded:
                    c.warning('UI: ' + _('Setting default theme'))
                    conf = common.config_default()
                    path = conf.get("Window","theme")
            c.debug("UI: Theme path: " + path)
            self.path = path
            self.load_xml(path + "/skin.xml")
            self.scale(self.cg.config.getint('Window', 'resize'))
            self.move(self.cg.config.getint("Window","x"),
                self.cg.config.getint("Window","y"))

        self.ontop = self.cg.config.getboolean("Window", "ontop")
        self.stick = self.cg.config.getboolean("Window", "stick")
        self.set_keep_above(self.ontop)


    def load_xml(self, filename):
        if self._loaded:
            self._unload()

        self.fixed = gtk.Fixed()
        self.add(self.fixed)

        dom = minidom.parse(filename)
        skinobj = dom.getElementsByTagName("skin")[0]
        try:
            self.width = int(skinobj.getAttribute("width"))
            self.height = int(skinobj.getAttribute("height"))
            if self.width < 1 or self.height < 1: raise Exception
            self.src_width = self.width
            self.src_height = self.height
        except:
            c.error('UI: error parsing theme width and height')
            sys.exit(1)
        for domitem in skinobj.childNodes:
            if domitem.nodeType == 1:
                type = domitem.nodeName
                item = False
                if type == "image":
                    self.add_image(domitem)
                elif type == "albumcover":
                    self.add_image(domitem,True)
                elif type== "rating":
                    self.add_rating(domitem)
                elif type in ('titlename', 'artistname', 'albumname'):
                    self.add_text(domitem,type[:-4])
                elif type in ('genre', 'tracknumber', 'year', 'length', 'time'):
                    self.add_text(domitem,type)
                elif type in ('quit', 'mute'):
                    self.add_button(domitem)
                elif type == "playercontrols":
                    for item in domitem.childNodes:
                        if item.nodeType == 1:
                            self.add_button(item)
                elif type == 'seekbar':
                    self.add_seekbar(domitem)
        if self._track:
            self.change_track(self._track)
        self._new_background()

        for w in self._widgets:
            self.fixed.put(w, w.size.x, w.size.y)

        self._loaded = True
        self.show_all()

    def _unload(self):
        self.fixed.destroy()
        for ob in self._observers:
            self.cg.detach(ob)
        self._observers = []
        self._images = []
        self._widgets = []
        self._loaded = False

    def _new_background(self):
        super(CoverGloobusUI,self).resize(self.width, self.height)
        self._background = cairo.ImageSurface(cairo.FORMAT_ARGB32,
            self.width, self.height)
        self._draw_background()

    def _draw_background(self):
        cr = gtk.gdk.CairoContext(cairo.Context(self._background))
        cr.set_operator(cairo.OPERATOR_CLEAR)
        cr.paint()
        cr.set_operator(cairo.OPERATOR_OVER)
        if self.cg.config.getboolean('Window', 'show_background'):
            self.draw_nice_background(cr,self.width, self.height)
        for i in self._images: i.draw(cr)
        self.queue_draw()

    def expose_event(self, widget, event):
        if self._updated:
            self._draw_background()
            self._updated = False
        cr = self.window.cairo_create()
        cr.rectangle(event.area.x, event.area.y,
            event.area.width, event.area.height)
        cr.clip()
        cr.set_operator(cairo.OPERATOR_CLEAR)
        cr.paint()
        cr.set_operator(cairo.OPERATOR_OVER)
        cr.set_source_surface(self._background)
        cr.paint()
        return False

    def draw_nice_background(self,cr,w,h):
        x = 0
        y = 0
        r = 15

        alpha = self.cg.config.getfloat('Window', 'background_opacity')
        cr.set_operator(cairo.OPERATOR_OVER)
        cr.set_source_rgba (0, 0, 0, alpha)

        cr.move_to  ( x+r,y )
        cr.line_to  ( x+w-r,y )
        cr.curve_to ( x+w-r,y,x+w,y,x+w,y+r )
        cr.line_to  ( x+w,y+h-r )
        cr.curve_to ( x+w,y+h-r,x+w,y+h,x+w-r,y+h )
        cr.line_to  ( x+r,y+h )
        cr.curve_to ( x+r,y+h,x,y+h,x,y+h-r )
        cr.line_to  ( x,y+r )
        cr.curve_to ( x,y+r,x,y,x+r,y)
        cr.fill     ( )

    def scale(self, percent):
        if percent < 1:
            print 'too little percent'
            return

        self.width  = int( self.src_width  / 100.0 * percent )
        self.height = int( self.src_height / 100.0 * percent )
        if self.width < MIN_SIZE:
            self.width = MIN_SIZE
            percent = float(self.width) / (self.src_width / 100.0)
            self.height = int( self.src_height / 100.0 * percent )
        if self.height < MIN_SIZE:
            self.height = MIN_SIZE
            percent = float(self.height) / (self.src_height / 100.0)
            self.width = int( self.src_width / 100.0 * percent )
        if self.width > gtk.gdk.screen_width():
            self.width = gtk.gdk.screen_width()
            percent = float(self.width) / (self.src_width / 100.0)
            self.height = int( self.src_height / 100.0 * percent )
        if self.height > gtk.gdk.screen_height():
            self.height = gtk.gdk.screen_height()
            percent = float(self.height) / (self.src_height / 100.0)
            self.width = int( self.src_width / 100.0 * percent )

        self.resize(self.width, self.height)

        for i in self._images:
            i.resize(percent)

        for w in self._widgets:
            w.resize(percent)
            self.fixed.move(w, w.size.x, w.size.y)

        self._new_background()

    def add_button(self, domitem):
        type = domitem.nodeName

        size = self.read_size(domitem)

        normal = domitem.getAttribute("src")
        if normal:
            normal = "%s/%s" % (self.path, normal)
        hover = domitem.getAttribute("hover")
        if hover:
            hover = "%s/%s" % (self.path, hover)
        pressed = domitem.getAttribute("pressed")
        if pressed:
            pressed = "%s/%s" % (self.path, pressed)

        if type == 'play':
            pause = domitem.getAttribute("pause")
            if pause:
                pause = "%s/%s" % (self.path, pause)
            pause_hover = domitem.getAttribute("pause_hover")
            if pause_hover:
                pause_hover = "%s/%s" % (self.path, pause_hover)
            pause_pressed = domitem.getAttribute("pause_pressed")
            if pause_pressed:
                pause_pressed = "%s/%s" % (self.path, pause_pressed)

            button = MultiStateButton(size)
            button.add_state(State.PAUSED, normal, hover, pressed)
            if pause or pause_hover or pause_pressed:
                button.add_state(State.PLAYING, pause, pause_hover, pause_pressed)
            ob = self.cg.attach(common.STATE, self.change_state, button)
            self._observers.append(ob)
            button.set_state(self.cg.state)
        #elif type == 'mute':
        #    unmute = domitem.getAttribute("unmute")
        #    if unmute:
        #        unmute = "%s/%s" % (self.path, unmute)
        #    unmute_hover = domitem.getAttribute("unmute_hover")
        #    if unmute_hover:
        #        unmute_hover = "%s/%s" % (self.path, unmute_hover)
        #    unmute_pressed = domitem.getAttribute("unmute_pressed")
        #    if unmute_pressed:
        #       unmute_pressed = "%s/%s" % (self.path, unmute_pressed)
        #
        #    button = MultiStateButton(size)
        #    button.add_state('unmuted', normal, hover, pressed)
        #    if unmute or unmute_hover or unmute_pressed:
        #        button.add_state('muted', unmute, unmute_hover, unmute_pressed)
        #    self._handler_ids.append(
        #        common.cg.connect('state-changed', self.change_state, button))
        else:
            button = Button(size)
            if normal:
                button.set_normal(normal)
            if hover:
                button.set_hover(hover)
            if pressed:
                button.set_pressed(pressed)

        if type == 'prev':
            button.connect('clicked', lambda w: self.cg.player.previous())
        elif type == 'play':
            button.connect('clicked', lambda w: self.cg.player.play())
        elif type == 'next':
            button.connect('clicked', lambda w: self.cg.player.next())
        elif type == 'mute':
            button.connect('clicked', lambda w, e: self.player.mute())
        elif type == 'quit':
            button.connect('clicked', lambda w,b: self.cg.quit())
        else:
            c.error('Unsupported button type: ' + type)
            return

        self._widgets.append(button)

    def add_image(self, domitem, cover=False):
        size = self.read_size(domitem)

        if cover: src = self.cg.cover
        else: src  = self.path + '/' + domitem.getAttribute("src")
        img = Image(size, src)

        round = domitem.getAttribute("round")
        if round:
            img.set_round(int(round))

        reflect = domitem.getAttribute("reflect")
        if reflect:
            img.set_reflection( Reflection( reflect ) )

        mask = domitem.getAttribute("mask")
        if mask:
            mask = self.path + '/' + mask
            if os.path.exists(mask):
                img.set_mask(mask)
        opacity = domitem.getAttribute("opacity")
        if opacity:
            try:
                img.set_opacity(float(opacity))
            except:
                print 'UI: wrong opacity value'

        self._images.append(img)
        if cover:
            ob = self.cg.attach(common.COVER, self.change_cover, img)
            self._observers.append(ob)



    def add_rating(self, domitem):
        size = self.read_size(domitem)

        try:
            spacing = int(domitem.getAttribute("spacing"))
        except:
            spacing = 0

        src_star   = self.path + "/" + domitem.getAttribute("star")
        src_nostar = self.path + "/" + domitem.getAttribute("nostar")
        src_hover  = domitem.getAttribute("hover")
        if src_hover: src_hover = self.path + "/" + src_hover
        src_pressed  = domitem.getAttribute("pressed")
        if src_pressed: src_pressed = self.path + "/" + src_pressed

        direction = domitem.getAttribute("direction")
        if direction and direction == 'vertical':
            rating = RatingV(size,spacing,
                src_star, src_nostar, src_hover, src_pressed)
        else:
            rating = RatingH(size,spacing,
                src_star, src_nostar, src_hover, src_pressed)

        rating.connect('set_rating', self.rating_clicked)

        reflect = domitem.getAttribute("reflect")
        if reflect:
            rating.set_reflection(Reflection(reflect))

        ob = self.cg.attach(common.TRACK, self.change_rating, rating)
        self._observers.append(ob)
        rating.set_rating(self.cg.track.rating)
        self._widgets.append(rating)

    def add_seekbar(self, domitem):
        size = self.read_size(domitem)
        back = domitem.getAttribute("back")
        top  = domitem.getAttribute("top")

        seekbar = HSlider(size)
        if back:
            seekbar.set_background(self.path + '/' + back)
        if top:
            seekbar.set_progress(self.path + '/' + top)

        for item in domitem.childNodes:
            if item.nodeType == 1 and item.nodeName == 'thumb':
                pass

        seekbar.set_max(self.cg.track.length)
        seekbar.set_value(self.cg.time)

        ob = self.cg.attach(common.TIME, lambda t: seekbar.set_value(t))
        self._observers.append(ob)
        ob = self.cg.attach(common.TRACK, lambda t: seekbar.set_max(t.length))
        self._observers.append(ob)
        seekbar.connect('value-changed', lambda w, v: self.cg.player.set_position(v))
        self._widgets.append(seekbar)

    def add_text(self, domitem, type):
        size = self.read_size(domitem)
        if size.width == 0:
            size.set_width(self.width - size.x)

        if type == 'time':
            text = Timer(size)
            ob = self.cg.attach(common.TIME, self.change_time, text)
            self._observers.append(ob)
            self.change_time(self.cg.time, text)
        elif type == 'length':
            text = Timer(size)
            ob = self.cg.attach(common.TRACK, self.change_text, text, type)
            self._observers.append(ob)
            self.change_text(self.cg.track, text, type)
        else:
            text = Text(size)
            ob = self.cg.attach(common.TRACK, self.change_text, text, type)
            self._observers.append(ob)
            self.change_text(self.cg.track, text, type)

        self._widgets.append(text)

        font = domitem.getAttribute("font")
        if font: text.set_font(pango.FontDescription(font))

        color = domitem.getAttribute("color")
        if color: text.set_color(self.get_rgba(color))

        shadowcolor = domitem.getAttribute("shadowcolor")
        if shadowcolor:
            shadowcolor = self.get_rgba(shadowcolor)
            try:
                shadow_x = int(domitem.getAttribute("shadow_x"))
                shadow_y = int(domitem.getAttribute("shadow_y"))
            except:
                shadow_x = 1
                shadow_y = 1
            text.set_shadowcolor(shadowcolor, shadow_x, shadow_y)

        maxchars = domitem.getAttribute("maxchars")
        try:
            text.set_maxchars(int(maxchars))
        except:
            pass

        align = domitem.getAttribute("align")
        if not align: align = 'left'
        text.set_align(align)

        valign = domitem.getAttribute("valign")
        if not valign: valign = 'top'
        text.set_valign(valign)

        text.set_wrap(domitem.getAttribute("wrap") == 'yes')

        long_text = self.cg.config.get('Window', 'long_text')
        if long_text == 'ellipsize':
            text.set_ellipsize(True)
        elif long_text == 'scroll':
            text.set_scroll(True)

    def get_rgba(self, color):
        if not color: return (1,1,1,1)
        return (
            int(color[1:3], 16) / 255.0,
            int(color[3:5], 16) / 255.0,
            int(color[5:7], 16) / 255.0,
            int(color[7:9], 16) / 255.0)

    def read_size(self, domitem):
        x = domitem.getAttribute("x")
        y = domitem.getAttribute("y")
        w = domitem.getAttribute("width")
        h = domitem.getAttribute("height")
        try:
            x = int(x)
            y = int(y)
            if w: w = int(w)
            else: w = 0
            if h: h = int(h)
            else: h = 0
        except:
            print 'UI: images sizes are wrong'

        return Rectangle(x,y,w,h)

    def button_clicked(self, widget, button):
        if button == 'prev':
            self.cg.player.previous()
        elif button == 'play':
            self.cg.player.play()
        elif button == 'next':
            self.cg.player.next()
        elif button == 'mute':
            self.cg.player.mute()
        return True

    def rating_clicked(self, widget, rating):
        if 'rating' in self.cg.player.capabilities:
            c.debug('UI: setting rating to ' + str(rating))
            self.cg.player.set_rating(rating)

    def change_state(self, state, button):
        if state == State.PLAYING:
            button.set_state(state)
        elif state in (State.PAUSED, State.STOPPED, State.CLOSED):
            button.set_state(State.PAUSED)

    def change_text(self, track, text, attr):
        if attr == 'length':
            text.set_time(track.length)
        elif hasattr(track, attr):
            text.set_text(str(getattr(track, attr)))

    def change_time(self, time, text):
        text.set_time(time)

    def change_rating(self, track, rating):
        rating.set_rating(track.rating)

    def change_cover(self, cover, image):
        image.set_image(cover)
        self._updated = True
        self.queue_draw()
