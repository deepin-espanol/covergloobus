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
import common
from xml.dom import minidom
from common import c
from common import _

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

    _time = -1
    _timer_id = 0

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
            self._px, self._py = event.x, event.y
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
        self._timers = []
        self._widgets = {}
        self._cover = None
        self._loaded = False
        if self._timer_id:
            gobject.source_remove(self._timer_id)
            self._timer_id = 0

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

        if 'rating' in self._widgets:
            self._widgets['rating'].set_rating(track.rating)


    def change_state(self, state):
        if 'play' in self._widgets:
            if state == 'playing':
                self._widgets['play'].set_playing(True)
            else:
                self._widgets['play'].set_playing(False)

    def add_button(self, domitem):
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
            c.error('UI: bad button size values:'+str(x)+' '+str(y)+' '+str(w)+' '+str(h))
            sys.exit(1)
        size = Rectangle(x,y,w,h)

        normal = self.path + "/" + domitem.getAttribute("src")
        hover = domitem.getAttribute("hover")
        if hover: hover = self.path + "/" + hover
        pressed = domitem.getAttribute("pressed")
        if pressed: pressed = self.path + "/" + pressed
        pause = domitem.getAttribute("pause")
        if pause: pause = self.path + "/" + pause
        pause_hover = domitem.getAttribute("pause_hover")
        if pause_hover: pause_hover = self.path + "/" + pause_hover
        pause_pressed = domitem.getAttribute("pause_pressed")
        if pause_pressed: pause_pressed = self.path + "/" + pause_pressed
        type = domitem.nodeName
        if type == 'prev' and 'prev' not in self._widgets:
            self._widgets['prev'] = PlayerButton(size, normal, hover, pressed)
            self._widgets['prev'].connect("button_press_event",
                self.button_clicked, 'prev')
        elif type == 'play' and 'play' not in self._widgets:
            self._widgets['play'] = PlayButton(size, normal, hover, pressed,
                pause, pause_hover, pause_pressed)
            self._widgets['play'].connect("button_press_event",
                self.button_clicked, 'play')
        elif type == 'next' and 'next' not in self._widgets:
            self._widgets['next'] = PlayerButton(size, normal,hover,pressed)
            self._widgets['next'].connect("button_press_event",
                self.button_clicked, 'next')

    def add_image(self, domitem, cover=False):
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

        size = Rectangle(x,y,w,h)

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
                img.set_mask(Image(size, mask))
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
            if not self._timer_id and self.player:
                if 'time' in self.player.capabilities:
                    self._timer_id = gobject.timeout_add(500, self.update_timers)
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

    def set_player(self, player):
        self.player = player
        if len(self._timers) > 0:
            if not self._timer_id and 'time' in player.capabilities:
                self._timer_id = gobject.timeout_add(500, self.update_timers)
            elif self._timer_id and 'time' not in player.capabilities:
                gobject.source_remove(self._timer_id)
                self._timer_id = 0
                for timer in self._timers:
                    timer.set_time(0)

    def button_clicked(self, widget, event, button):
        if self.player:
            if button is 'prev':
                self.player.previous(None,None)
            elif button is 'play':
                self.player.play(None,None)
            elif button is 'next':
                self.player.next(None,None)
        return True

    def rating_clicked(self, widget, rating):
        if self.player and self.player.can_set_rating():
            c.debug('UI: setting rating to ' + str(rating))
            self.player.set_rating(rating)

    def update_timers(self):
        time = self.player.get_position()
        if self._time != time:
            print 'time: %d' %(time,)
            for timer in self._timers:
                timer.set_time(time)
            self._time = time
        return True

class Text(gtk.EventBox):
    def __init__(self, size, text=''):
        super(Text,self).__init__()
        self.set_visible_window(False)

        self.surface = None
        self.reflect = None
        self.size = size
        self.color = (1,1,1,1)
        self.shadowcolor = None
        self.maxchars = 0
        self.wrap = False
        self.align = pango.ALIGN_LEFT
        self.valign = 'top'
        self.layout = self.create_pango_layout(text)
        self.set_font(pango.FontDescription('Liberation 12'))
        self.layout.set_wrap(pango.WRAP_WORD_CHAR)
        self.set_text(text)

        self.set_size_request(self.size.width, self.size.height)

    def set_width(self, width):
        if width > 0:
            self.layout.set_width(width*pango.SCALE)

    def set_font(self,font):
        self.layout.set_font_description(font)
        self.font_size = font.get_size()

    def set_color(self, color):
        self.color = color

    def set_shadowcolor(self, color, x ,y):
        self.shadowcolor = color
        self.shadow_x = x
        self.shadow_y = y

    def set_align(self, align):
        if align == 'left':
            self.align = pango.ALIGN_LEFT
        elif align == 'center':
            self.align = pango.ALIGN_CENTER
        elif align == 'right':
            self.align = pango.ALIGN_RIGHT
        self.layout.set_alignment(self.align)

    def set_valign(self, valign):
        if valign in ['top', 'center', 'bottom']:
            self.valign = valign

    def set_maxchars(self, maxchars):
        if maxchars >= 0:
            self.maxchars = maxchars

    def set_wrap(self, wrap):
        if wrap:
            self.wrap = True
            self.layout.set_width(self.size.width)
        else:
            self.wrap = False
            self.layout.set_width(-1)

    def set_reflection(self, reflect):
        self.reflect = reflect
        self.src_reflect = reflect

    def set_text(self, text):
        if self.maxchars:
            text = text.decode('utf-8')
            if len(text) > self.maxchars:
                text = text[:self.maxchars] + '...'
            text = text.encode('utf-8')

        self.layout.set_text(text)
        ext = self.layout.get_pixel_extents()
        w = ext[1][0] + ext[1][2]
        h = ext[1][1] + ext[1][3]
        if self.wrap or self.align == pango.ALIGN_LEFT:
            x = 0
        else:
            if self.align == pango.ALIGN_CENTER:
                x = (self.size.width - w)/2
            else:
                x = self.size.width - w
        if self.valign == 'top':
            y = 0
        elif self.valign == 'center':
            y = (self.size.height - h)/2
        elif self.valign == 'bottom':
            y = self.size.height - h

        if not self.size.src.height:
            self.size.height = h
            self.set_size_request(self.size.width, self.size.height)
        self.surface = cairo.ImageSurface(cairo.FORMAT_ARGB32,
            self.size.width, self.size.height)
        ctx = gtk.gdk.CairoContext(cairo.Context(self.surface))
        if self.shadowcolor:
            self.draw_text(ctx, self.shadowcolor,
                x + self.shadow_x, y + self.shadow_y)
        self.draw_text(ctx, self.color, x, y)
        self.queue_draw()

    def do_expose_event(self, event):
        ctx = self.window.cairo_create()
        ctx.rectangle(self.size.x, self.size.y,
            self.size.width, self.size.height)
        ctx.clip()
        ctx.set_source_surface(self.surface,self.size.x, self.size.y)
        ctx.paint()

    def draw_text(self, ctx, color, x, y):
        ctx.save()
        ctx.translate(x,y)
        ctx.set_source_rgba(color[0], color[1], color[2], color[3])
        ctx.show_layout(self.layout)
        ctx.restore()

    def resize(self, percent):
        self.size.resize(percent)
        font = self.layout.get_font_description()
        font.set_size( int( self.font_size / 100 * percent ) )
        self.layout.set_font_description(font)
        if self.wrap:
            self.layout.set_width(self.size.width * pango.SCALE)
        self.set_text(self.layout.get_text())
        self.set_size_request(self.size.width, self.size.height)

class Timer(Text):
    def set_time(self, time):
        self.set_text('%02d:%02d' % (time/60, time%60))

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

# =============================== RATING WIDGET ============================== #

class Rating(gtk.EventBox):
    __gsignals__ = {
        'set_rating': (gobject.SIGNAL_RUN_LAST, gobject.TYPE_NONE, (int,)),
    }

    def __init__(self, size, spacing,
            src_star, src_nostar, src_hover, src_pressed, number=5, rating=0):
        super(Rating,self).__init__()
        self.set_visible_window(False)
        self.size = size
        self.spacing = spacing
        self.src_spacing = spacing
        self.number = number
        self.rating = rating
        self.src_rating = rating

        self.star = Image(size, src_star)
        self.nostar = Image(size, src_nostar)

        if src_hover:
            self.hover = Image(size, src_hover)
        else:
            self.hover = None

        if src_pressed:
            self.pressed = Image(size, src_pressed)
        else:
            self.pressed = None

        self.current = self.star

        self.hovered = False

        self.reflect = None

        self.w = self.get_width()
        self.h = self.get_height()
        self.set_size_request(self.w, self.h)

        self.connect("motion_notify_event", self.motion_notify_event)
        self.set_events(gtk.gdk.POINTER_MOTION_MASK
            | gtk.gdk.POINTER_MOTION_HINT_MASK)

    def do_expose_event(self, event):
        pass

    def do_button_press_event(self, event):
        if self.pressed:
            self.current = self.pressed
            self.queue_draw()
        return True

    def do_button_release_event(self, event):
        if event.x >= 0 and event.y >=0 and event.x <= self.w and event.y <= self.h:
            rating = self.check_rating(event)
            self.set_rating(rating)
            self.emit('set_rating', rating)
        if self.pressed:
            if self.hovered:
                self.current = self.hover
            else:
                self.current = self.star
            self.queue_draw()
        return True

    def do_enter_notify_event(self, event):
        self.hovered = True
        if self.hover:
            self.current = self.hover
            self.queue_draw()
        return True

    def do_leave_notify_event(self, event):
        self.hovered = False
        if self.hover:
            self.current = self.star
            self.queue_draw()
        self.set_rating(self.src_rating)
        return True

    def motion_notify_event(self, widget, event):
        self.set_rating(self.check_rating(event), True)

    def set_rating(self, rating,tmp=False):
        if not tmp:
            self.src_rating = rating
        self.rating = rating
        self.queue_draw()

    def get_width(self):
        pass

    def get_height(self):
        pass

    def check_rating(self, event):
        pass

    def resize(self, percent):
        self.size.resize(percent)
        self.spacing = int( self.src_spacing / 100.0 * percent )
        if self.reflect: self.reflect.resize(percent)
        self.star.resize(percent, False)
        self.nostar.resize(percent, False)
        if self.hover: self.hover.resize(percent, False)
        if self.pressed: self.pressed.resize(percent, False)

        self.w = self.get_width()
        self.h = self.get_height()
        self.set_size_request(self.w, self.h)

class RatingH(Rating):
    def __init__(self, size, spacing,
            src_star, src_nostar, src_hover, src_pressed, number=5, rating=0):
        super(RatingH, self).__init__(size, spacing,
            src_star, src_nostar, src_hover, src_pressed, number, rating)

    def do_expose_event(self, event):
        cr = self.window.cairo_create()
        w = 0
        for i in range(1,self.number+1):
            if i <= self.rating: img = self.current
            else: img = self.nostar
            img.draw(cr,self.size.x + w, self.size.y)
            w += self.size.width + self.spacing

    def get_width(self):
        return (self.size.width * self.number) + (self.spacing * (
            self.number-1))

    def get_height(self):
        if self.reflect:
            return self.size.height + self.reflect.gap + self.reflect.height
        else:
            return self.size.height

    def check_rating(self, event):
        rating = 0
        w = 0
        while event.x > w:
            rating += 1
            w += self.spacing + self.size.width
        return rating

    def set_reflection(self, reflect):
        self.reflect = reflect
        for img in (self.star, self.nostar, self.hover, self.pressed):
            if img: img.set_reflection(reflect)
        self.set_size_request(self.w,
            self.size.height + reflect.gap + reflect.height)

class RatingV(Rating):
    def __init__(self, size, spacing,
            src_star, src_nostar, src_hover, src_pressed, number=5, rating=0):
        super(RatingV, self).__init__(size, spacing,
            src_star, src_nostar, src_hover, src_pressed, number, rating)

    def do_expose_event(self, event):
        cr = self.window.cairo_create()
        h = (self.size.height * (self.number-1)) + (self.spacing * (
            self.number-2))
        ref = True
        for i in range(1,self.number+1):
            if i <= self.rating: img = self.current
            else: img = self.nostar
            img.draw(cr,self.size.x, self.size.y + h, ref)
            h -= self.size.height + self.spacing
            ref = False

    def get_width(self):
        return self.size.width

    def get_height(self):
        if self.reflect:
            return (self.size.height * self.number) + (self.spacing * (
                self.number - 1)) + self.reflect.gap + self.reflect.height
        else:
            return (self.size.height * self.number) + (self.spacing * (
                self.number - 1))

    def check_rating(self, event):
        rating = 6
        h = 0
        while event.y > h:
            rating -= 1
            h += self.spacing + self.size.height
        return rating

    def set_reflection(self, reflect):
        self.reflect = reflect
        for img in (self.star, self.nostar, self.hover, self.pressed):
            if img: img.set_reflection(reflect)
        self.set_size_request(self.size.width,
            self.h + reflect.gap + reflect.height)

class Image(object):
    def __init__(self, size, src=None):
        super(Image,self).__init__()
        self.size = size
        self.vector = False
        self.src = None
        self.source = None
        self.surface = None
        self.mask = None
        self.opacity = 1
        self.round = 0
        self.reflect = None
        if src:
            self.set_image(src)

    def set_image(self, src):
        if not src:
            self.source = None
            self.surface = None
            self.src = ''
            return True
        if src == self.src:
            return False
        if not os.path.exists(src):
            print 'file not found'
            sys.exit(1)
        self.src = src
        l = len(src)
        if src[l-3:] == 'svg':
            self.vector = True
            self.source = rsvg.Handle(file=src)
            if not self.size.width or not self.size.height:
                width, height = self.source.get_dimension_data()[:2]
                self.size.set_width(width)
                self.size.set_height(height)

        else:
            try:
                self.source = gtk.gdk.pixbuf_new_from_file(src)
            except glib.GError as error:
                c.warning(_("Error loading image file.") + " " + error.message)
                self.source = None
                self.surface = None
                self.src = ''
                return
            except:
                c.warning(_("Error loading image file."))
                self.source = None
                self.surface = None
                self.src = ''
                return
            if not self.size.width or not self.size.height:
                self.size.set_width(self.source.get_width())
                self.size.set_height(self.source.get_height())
        self.paint_surface()
        return True

    def paint_surface(self):
        if not self.source:
            self.surface = None
            return
        self.surface = cairo.ImageSurface(cairo.FORMAT_ARGB32,
                self.size.width, self.size.height)
        ctx = gtk.gdk.CairoContext(cairo.Context(self.surface))
        if self.vector:
            width, height = self.source.get_dimension_data()[:2]
            ctx.scale( float(self.size.width) / float(width),
                      float(self.size.height) / float(height))
            self.source.render_cairo(ctx)
        else:
            ctx.set_source_pixbuf(self.source.scale_simple( self.size.width,
                self.size.height, gtk.gdk.INTERP_BILINEAR), 0, 0)
            ctx.paint()

        if self.mask:
            self.apply_mask()

    def apply_mask(self):
        if self.surface:
            ctx = cairo.Context(self.surface)
            ctx.set_operator(cairo.OPERATOR_DEST_IN)
            self.mask.draw(ctx,0,0)

    def resize(self, percent=None, full=True):
        percent = float(percent)
        if full:
            self.size.resize(percent)
            if self.reflect: self.reflect.resize(percent)
        if self.round: self.round = self.src_round / 100.0 * percent
        self.paint_surface()

    def draw(self,ctx, x=None, y=None, ref=True):
        if not self.surface:
            return

        if x is None:
            x = self.size.x
        if y is None:
            y = self.size.y
        if not self.surface:
            return

        ctx.save()
        ctx.translate(float(x), float(y))
        if self.round:
            self.clip_round(ctx)
        ctx.set_source_surface(self.surface)
        ctx.paint_with_alpha(self.opacity)
        ctx.restore()

        if ref and self.reflect:
            ctx.save()
            x = float(x)
            y = float(y + 2 * self.size.height + self.reflect.gap)
            ctx.translate(x, y)
            ctx.scale(1, -1)
            if self.round:
                self.clip_round(ctx)
            linear = cairo.LinearGradient(0 ,self.size.height, 0,
                self.size.height - self.reflect.height)
            linear.add_color_stop_rgba(0, 0, 0, 0, self.reflect.alpha)
            linear.add_color_stop_rgba(1, 0, 0, 0, 0)
            ctx.set_source_surface(self.surface)
            ctx.mask(linear)
            ctx.restore()

    def clip_round(self,ctx,x=0,y=0):
        w = self.size.width
        h = self.size.height
        r = self.round

        ctx.move_to  ( x+r,y )
        ctx.line_to  ( x+w-r,y )
        ctx.curve_to ( x+w-r,y,x+w,y,x+w,y+r )
        ctx.line_to  ( x+w,y+h-r )
        ctx.curve_to ( x+w,y+h-r,x+w,y+h,x+w-r,y+h )
        ctx.line_to  ( x+r,y+h )
        ctx.curve_to ( x+r,y+h,x,y+h,x,y+h-r )
        ctx.line_to  ( x,y+r )
        ctx.curve_to ( x,y+r,x,y,x+r,y)
        ctx.clip     ( )

    def get_width(self):
        return self.size.width
    def get_height(self):
        return self.size.height

    def set_mask(self, mask):
        self.mask = mask
        #self.mask.size.set_width(self.size.width)
        #self.mask.size.set_height(self.size.height)
        self.apply_mask()

    def set_opacity(self, opacity):
        if opacity >= 0 and opacity <= 1:
            self.opacity = opacity
        else:
            raise ValueError

    def set_reflection(self, reflect):
        self.reflect = reflect

    def set_round(self,round):
        if round > 0:
            if round > (self.size.width/2) or round > (self.size.height/2):
                return
            self.round = round
            self.src_round = round

class Rectangle(gtk.gdk.Rectangle):
    def __init__(self, x=0, y=0, width=0, height=0):
        super(Rectangle, self).__init__(x, y, width, height)
        self.src = gtk.gdk.Rectangle(x, y, width, height)

    def resize(self, percent):
        percent = float(percent)
        self.x = int(float(self.src.x) / 100.0 * percent)
        self.y = int(float(self.src.y) / 100.0 * percent)
        self.width = int(  float(self.src.width)  / 100.0 * percent)
        if self.width < 1: self.width = 1
        self.height = int( float(self.src.height) / 100.0 * percent)
        if self.height < 1: self.height = 1

    def set_x(self, x):
        self.x = x
        self.src.x = x

    def set_y(self, y):
        self.y = y
        self.src.y = y

    def set_width(self, width):
        self.width = width
        self.src.width = width

    def set_height(self, height):
        self.height = height
        self.src.height = height

class Reflection:
    def __init__(self, str):
        ref = [0,0,0]
        i = 0
        for c in str:
            if c == '-':
                i += 1
            elif not c.isdigit():
                print 'error in reflect option 1'
                sys.exit(1)
            else:
                ref[i] = ref[i]*10 + int(c)
        if not ref[1]:
            print 'error in reflect option 2'
            sys.exit(1)

        if not ref[2]:
            ref[2] = 0.5
        else:
            ref[2] = ref[2] / 100.0

        self.gap = ref[0]
        self.src_gap = ref[0]
        self.height = ref[1]
        self.src_height = ref[1]
        self.alpha = ref[2]

    def resize(self, percent):
        percent = float(percent)
        self.gap = int(float(self.src_gap) / 100.0 * percent)
        self.height = int(float(self.src_height) / 100.0 * percent)
        if self.height < 1: self.height = 1

# ============================================================================ #

gobject.type_register(PlayButton)
gobject.type_register(PlayerButton)
gobject.type_register(RatingH)
gobject.type_register(RatingV)
gobject.type_register(Text)
