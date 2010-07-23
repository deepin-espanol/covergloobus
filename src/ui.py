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

import cairo, gobject, gtk, glib, os.path, pango, rsvg, string, sys

from xml.dom import minidom

import common

from common import c
from common import _
from widgets.button import Button, MultiStateButton
from widgets.image import Image
from widgets.rating import RatingH, RatingV
from widgets.seekbar import HSlider, VSlider
from widgets.text import Text, Timer
from widgets import Rectangle, Reflection

class CoverGloobusUI(gtk.Window):
    player = None
    config = None

    _pt = False
    _px = 0
    _py = 0

    _images = []
    _timers = []
    _widgets = {}
    _cover = None
    _background = None
    _loaded = False
    _track = False

    def __init__(self, config):
        super(CoverGloobusUI,self).__init__()
        self.config = config

        self.set_app_paintable(True)
        self.set_colormap( self.get_screen().get_rgba_colormap())
        self.set_icon_from_file(common.ICON_PATH)
        self.set_keep_below(True)
        self.stick()
        self.set_title('CoverGloobus')
        self.set_size_request(1,1)

        self.set_type_hint(gtk.gdk.WINDOW_TYPE_HINT_DOCK)

        self.move(self.config.getint("StartPosition","x"),
            self.config.getint("StartPosition","y"))

        self.add_events(gtk.gdk.BUTTON_PRESS_MASK)
        self.add_events(gtk.gdk.BUTTON_RELEASE_MASK)
        self.add_events(gtk.gdk.POINTER_MOTION_MASK)

        self.connect('button-press-event', self.button_press)
        self.connect('button-release-event', self.button_release)
        self.connect('motion-notify-event', self.motion_notify)
        self.connect("expose_event", self.expose_event)

        self.show()

    def button_press(self, widget, event):
        if event.button == 1 and not self.config.getboolean("DesktopStick", "value"):
            self._pt = True
            #self._px, self._py = event.x, event.y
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
            self.move(int(event.x_root-self._px),int(event.y_root-self._py))
        return False

    def load_theme(self, path):
        if path != self.path:
            if not os.path.exists(path + "/skin.xml"):
                c.warning('UI: ' + _('Theme not found'))
                c.debug('UI: Theme not found: ' + path)
                if not self._loaded:
                    c.warning('UI: ' + _('Setting default theme'))
                    conf = common.config_default()
                    path = conf.get("Theme","path")
                    self.path = path
                    self.load_xml(path + "/skin.xml")
            else:
                c.debug("UI: Theme path: " + path)
                self.path = path
                self.load_xml(path + "/skin.xml")
        self.move(self.config.getint("StartPosition","x"),
            self.config.getint("StartPosition","y"))


    def load_xml(self, filename):
        if self._loaded:
            self._unload()
        #if not os.path.exists(filename):
        #    c.error('UI: skin.xml not found in ' + filename)
        #    sys.exit(1)
        self.fixed = gtk.Fixed()
        self.add(self.fixed)
        #self.path = os.path.expanduser(os.path.dirname(filename))
        c.debug("UI: Theme path: " + self.path)
        dom = minidom.parse(filename)
        skinobj = dom.getElementsByTagName("skin")[0]
        c.info("UI: Theme: " + skinobj.getAttribute("name"))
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
                elif type == "playercontrols":
                    for item in domitem.childNodes:
                        if item.nodeType == 1:
                            self.add_button(item)
                elif type == 'seekbar':
                    self.add_seekbar(domitem)
        if self._track:
            self.change_track(self._track)
        self._new_background()
        for w in self._widgets.itervalues():
            self.fixed.put(w, w.size.x, w.size.y)

        self._loaded = True
        self.show_all()

    def _unload(self):
        self.fixed.destroy()
        self._images = []
        for timer in self._timers:
            common.cg.remove_timer(timer.set_time)
        self._timers = []
        self._widgets = {}
        self._cover = None
        self._loaded = False

    def _new_background(self):
        #self.set_size_request(self.width, self.height)
        super(CoverGloobusUI,self).resize(self.width, self.height)
        #self.resize(self.width, self.height)
        self._background = cairo.ImageSurface(cairo.FORMAT_ARGB32,
            self.width, self.height)
        self._draw_background()

    def _draw_background(self):
        cr = gtk.gdk.CairoContext(cairo.Context(self._background))
        cr.set_operator(cairo.OPERATOR_CLEAR)
        cr.paint()
        cr.set_operator(cairo.OPERATOR_OVER)
        if self.config.getboolean('Background', 'show'):
            self.draw_nice_background(cr,self.width,self.height)
        for i in self._images: i.draw(cr)
        self.queue_draw()


    def expose_event(self, widget, event):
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

        alpha = self.config.getfloat('Background', 'opacity')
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

        min = 50

        self.width  = int( self.src_width  / 100.0 * percent )
        self.height = int( self.src_height / 100.0 * percent )
        if self.width < min:
            self.width = min
            percent = min / (self.src_width / 100.0)
            self.height = int( self.src_height / 100.0 * percent )
        if self.height < min:
            self.height = min
            percent = min / (self.src_height / 100.0)
            self.width = int( self.src_width / 100.0 * percent )
        if self.width > gtk.gdk.screen_width():
            self.width = gtk.gdk.screen_width()
            percent = float(self.width) / (self.src_width / 100.0)
            self.height = int( self.src_height / 100.0 * percent )
        if self.height > gtk.gdk.screen_height():
            self.height = gtk.gdk.screen_height()
            percent = float(self.height) / (self.src_height / 100.0)
            self.width = int( self.src_width / 100.0 * percent )

        #self.set_size_request(self.width, self.height)
        self.resize(self.width, self.height)

        for i in self._images:
            i.resize(percent)

        for w in self._widgets.itervalues():
            w.resize(percent)
            self.fixed.move(w, w.size.x, w.size.y)

        self._new_background()

    def change_track(self, track):
        self._track = track
        if self._cover:
            if self._cover.set_image(track.cover):
                self._draw_background()
        for x in ('title', 'album', 'artist', 'genre', 'year', 'tracknumber'):
            if x in self._widgets:
                self._widgets[x].set_text( str( getattr( track, x ) ) )
        if 'length' in self._widgets:
            self._widgets['length'].set_time(track.length)
        if 'seekbar' in self._widgets:
            self._widgets['seekbar'].set_max(track.length)

        if 'rating' in self._widgets:
            self._widgets['rating'].set_rating(track.rating)


    def change_state(self, state):
        if 'play' in self._widgets:
            if state == 'playing':
                self._widgets['play'].set_state('playing')
            else:
                self._widgets['play'].set_state('paused')

    def add_button(self, domitem):
        type = domitem.nodeName

        #x = domitem.getAttribute("x")
        #y = domitem.getAttribute("y")
        #w = domitem.getAttribute("width")
        #h = domitem.getAttribute("height")
        #try:
        #    x = int(x)
        #    y = int(y)
        #    if w: w = int(w)
        #    else: w = 0
        #    if h: h = int(h)
        #    else: h = 0
        #except:
        #    c.error('UI: bad button size values:'+str(x)+' '+str(y)+' '+str(w)+' '+str(h))
        #    sys.exit(1)
        #size = Rectangle(x,y,w,h)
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
            button.add_state('paused', normal, hover, pressed)
            if pause or pause_hover or pause_pressed:
                button.add_state('playing', pause, pause_hover, pause_pressed)
        else:
            button = Button(size)
            if normal:
                button.set_normal(normal)
            if hover:
                button.set_hover(hover)
            if pressed:
                button.set_pressed(pressed)

        if type in ('prev', 'play', 'next'):
            button.connect('clicked', self.button_clicked, type)
            self._widgets[type] = button



        #hover = domitem.getAttribute("hover")
        #if hover: hover = self.path + "/" + hover
        #pressed = domitem.getAttribute("pressed")
        #if pressed: pressed = self.path + "/" + pressed
        #pause = domitem.getAttribute("pause")
        #if pause: pause = self.path + "/" + pause
        #pause_hover = domitem.getAttribute("pause_hover")
        #if pause_hover: pause_hover = self.path + "/" + pause_hover
        #pause_pressed = domitem.getAttribute("pause_pressed")
        #if pause_pressed: pause_pressed = self.path + "/" + pause_pressed

        #if type == 'prev' and 'prev' not in self._widgets:
        #    self._widgets['prev'] = PlayerButton(size, normal, hover, pressed)
        #    self._widgets['prev'].connect("button_press_event",
        #        self.button_clicked, 'prev')
        #elif type == 'play' and 'play' not in self._widgets:
        #    self._widgets['play'] = PlayButton(size, normal, hover, pressed,
        #        pause, pause_hover, pause_pressed)
        #    self._widgets['play'].connect("button_press_event",
        #        self.button_clicked, 'play')
        #elif type == 'next' and 'next' not in self._widgets:
        #    self._widgets['next'] = PlayerButton(size, normal,hover,pressed)
        #    self._widgets['next'].connect("button_press_event",
        #       self.button_clicked, 'next')

    def add_image(self, domitem, cover=False):
        #x = domitem.getAttribute("x")
        #y = domitem.getAttribute("y")
        #w = domitem.getAttribute("width")
        #h = domitem.getAttribute("height")
        #try:
        #    x = int(x)
        #    y = int(y)
        #    if w: w = int(w)
        #    else: w = 0
        #    if h: h = int(h)
        #    else: h = 0
        #except:
        #    print 'UI: images sizes are wrong'

        #size = Rectangle(x,y,w,h)
        size = self.read_size(domitem)

        if cover: src = None
        else: src  = self.path + '/' + domitem.getAttribute("src")
        img = Image(size, src)

        round = domitem.getAttribute("round")
        if round: img.set_round(int(round))

        reflect = domitem.getAttribute("reflect")
        if reflect: img.set_reflection( Reflection( reflect ) )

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
        if cover: self._cover = img

    def add_rating(self, domitem):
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
            c.error('UI: bad rating size values:'+str(x)+' '+str(y)+' '+str(w)+' '+str(h))
            sys.exit(1)
        size = Rectangle(x,y,w,h)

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
            self._widgets['rating'] = RatingV(size,spacing,
                src_star, src_nostar, src_hover, src_pressed)
        else:
            self._widgets['rating'] = RatingH(size,spacing,
                src_star, src_nostar, src_hover, src_pressed)

        self._widgets['rating'].connect('set_rating', self.rating_clicked)

        reflect = domitem.getAttribute("reflect")
        if reflect:
            self._widgets['rating'].set_reflection(Reflection(reflect))

    def add_seekbar(self, domitem):
        size = self.read_size(domitem)
        back = domitem.getAttribute("back")
        top  = domitem.getAttribute("top")

        seekbar = HSlider(size)
        if back:
            seekbar.set_background(self.path + '/' + back)
        if top:
            seekbar.set_progress(self.path + '/' + top)
        #seekbar = Seekbar(size, back, top)
        #self._timers.append(seekbar)
        self._widgets['seekbar'] = seekbar
        #common.cg.add_timer(seekbar.set_time)
        common.cg.add_timer(seekbar.set_value)
        seekbar.connect('value-changed',
            lambda w, v: common.cg.player.set_position(v))

    def add_text(self, domitem, type):
        x = domitem.getAttribute("x")
        y = domitem.getAttribute("y")
        w = domitem.getAttribute("width")
        h = domitem.getAttribute("height")
        try:
            x = int(x)
            y = int(y)
            if w: w = int(w)
            else: w = self.width - x
            if h: h = int(h)
            else: h = 0
        except:
            c.error('UI: bad text size values:'+str(x)+' '+str(y)+' '+str(w)+' '+str(h))
            sys.exit(1)
        size = Rectangle(x,y,w,h)

        if type == 'time':
            text = Timer(size)
            self._timers.append(text)
            common.cg.add_timer(text.set_time)
        elif type == 'length':
            text = Timer(size)
            #self._widgets['length'] = text
        else:
            text = Text(size)
        self._widgets[type] = text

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

    def get_rgba(self, color):
        if not color: return (1,1,1,1)
        return (
            int(color[1:3], 16)/255.0,
            int(color[3:5], 16)/255.0,
            int(color[5:7], 16)/255.0,
            int(color[7:9], 16)/255.0
        )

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

    def set_player(self, player):
        self.player = player

    def button_clicked(self, widget, button):
        if self.player:
            if button == 'prev':
                self.player.previous(None,None)
            elif button == 'play':
                self.player.play(None,None)
            elif button == 'next':
                self.player.next(None,None)
        return True

    def rating_clicked(self, widget, rating):
        if self.player and self.player.can_set_rating():
            c.debug('UI: setting rating to ' + str(rating))
            self.player.set_rating(rating)
