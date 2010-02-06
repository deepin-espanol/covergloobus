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

import cairo, gobject, gtk, os.path, pango, rsvg, string, sys
import common
from xml.dom import minidom
from common import c

class CoverGloobusUI(gtk.Window):
    def __init__(self):      
        super(CoverGloobusUI,self).__init__()
        self.config = None
        self.player = None
        self._images = []
        self._widgets = {}
        self._cover = None
        self._background = None
        self._loaded = False
        self._track = False
        
        self.connect("expose_event", self.expose_event)
        self.set_app_paintable(True)
        self.set_colormap( self.get_screen().get_rgba_colormap())
        self.set_icon_from_file(common.ICON_PATH)
        self.set_property    ("skip-taskbar-hint", True)
        self.set_property    ("skip-pager-hint", True)
        self.set_keep_below(True)
        self.set_decorated(False)
        self.stick()
        self.set_resizable(False)
        self.set_title('CoverGloobus')

    def load_theme(self, path):
        if path == self.path:
            return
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
                elif type in ('genre', 'tracknumber', 'year'):
                    self.add_text(domitem,type)
                elif type == "playercontrols":
                    for item in domitem.childNodes:
                        if item.nodeType == 1:
                            self.add_button(item)
        if self._track:
            self.change_track(self._track)
        self._new_background()
        for w in self._widgets.itervalues():
            self.fixed.put(w, w.x, w.y)

        self._loaded = True
        self.show_all()

    def _unload(self):
        self.fixed.destroy()
        self._images = []
        self._widgets = {}
        self._cover = None
        self._loaded = False

    def _new_background(self):
        self.set_size_request(self.width, self.height)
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
        cr.reset_clip()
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

    def resize(self, percent):
        if percent < 1:
            print 'too little percent'
            return
        self.width  = int( self.src_width  / 100.0 * percent )
        self.height = int( self.src_height / 100.0 * percent )
        if self.width < 100:
            self.width = 100
            percent = 100.0 / (self.src_width / 100.0)
            self.height = int( self.src_height / 100.0 * percent )
        if self.height < 100:
            self.height = 100
            percent = 100.0 / (self.src_height / 100.0)
            self.width = int( self.src_width / 100.0 * percent )
        if self.width > gtk.gdk.screen_width():
            self.width = gtk.gdk.screen_width()
            percent = float(self.width) / (self.src_width / 100.0)
            self.height = int( self.src_height / 100.0 * percent )
        if self.height > gtk.gdk.screen_height():
            self.height = gtk.gdk.screen_height()
            percent = float(self.height) / (self.src_height / 100.0)
            self.width = int( self.src_width / 100.0 * percent )

        self.set_size_request(self.width, self.height)
        
        for i in self._images:
            i.resize(percent)

        for w in self._widgets.itervalues():
            w.resize(percent)
            self.fixed.move(w, w.x, w.y)
        
        self._new_background()

    def change_track(self, track):
        self._track = track
        if self._cover:
            self._cover.set_image(track.cover)
        for x in ('title', 'album', 'artist', 'genre', 'year', 'tracknumber'):
            if x in self._widgets:
                self._widgets[x].set_text( str( getattr( track, x ) ) )
        
        if 'rating' in self._widgets:
            self._widgets['rating'].set_rating(track.rating)

        self._draw_background()

    def change_state(self, state):
        if 'play' in self._widgets:
            if state == 'playing':
                self._widgets['play'].set_playing(True)
            else:
                self._widgets['play'].set_playing(False)

    def add_image(self, domitem, cover=False):
        w = domitem.getAttribute("width")
        h = domitem.getAttribute("height")
        if w: w = int(w)
        else: w = 0
        if h: h = int(h)
        else: h = 0
        x = int(domitem.getAttribute("x"))
        y = int(domitem.getAttribute("y"))
        if cover:
            src = None
        else:
            src  = self.path + '/' + domitem.getAttribute("src")
        img = Image(src,x,y,w,h)

        round = domitem.getAttribute("round")
        if round:
            img.set_round(int(round))
        
        reflect = domitem.getAttribute("reflect")
        if reflect:
            img.set_reflection( self.calc_reflect( reflect ) )
        
        mask = domitem.getAttribute("mask")
        if mask:
            mask = self.path + '/' + mask
            if os.path.exists(mask):
                img.set_mask(Image(mask))
        opacity = domitem.getAttribute("opacity")
        if opacity:
            try:
                img.set_opacity(float(opacity))
            except:
                print 'UI: wrong opacity value'

        self._images.append(img)
        if cover:
            self._cover = img

    def add_widget(self, domitem, type):
        pass

    def add_button(self, item):
        x = item.getAttribute("x")
        y = item.getAttribute("y")
        w = item.getAttribute("width")
        h = item.getAttribute("height")
        try:
            x = int(x)
            y = int(y)
            if w: w = int(w)
            if h: h = int(h)
        except:
            c.error('UI: bad button size values:'+str(x)+' '+str(y)+' '+str(w)+' '+str(h))
            sys.exit(1)
        normal = self.path + "/" + item.getAttribute("src")
        hover = item.getAttribute("hover")
        if hover: hover = self.path + "/" + hover
        pressed = item.getAttribute("pressed")
        if pressed: pressed = self.path + "/" + pressed
        pause = item.getAttribute("pause")
        if pause: pause = self.path + "/" + pause
        pause_hover = item.getAttribute("pause_hover")
        if pause_hover: pause_hover = self.path + "/" + pause_hover
        pause_pressed = item.getAttribute("pause_pressed")
        if pause_pressed: pause_pressed = self.path + "/" + pause_pressed
        type = item.nodeName
        if type == 'prev' and 'prev' not in self._widgets:
            self._widgets['prev'] = PlayerButton(x, y, w, h,
                normal, hover, pressed)
            self._widgets['prev'].connect("button_press_event",
                self.button_clicked,'prev')
        elif type == 'play' and 'play' not in self._widgets:
            self._widgets['play'] = PlayButton(x, y, w, h,
                normal, hover, pressed, pause, pause_hover, pause_pressed)
            self._widgets['play'].connect("button_press_event",
                self.button_clicked, 'play')
        elif type == 'next' and 'next' not in self._widgets:
            self._widgets['next'] = PlayerButton(x, y, w, h, normal,hover,pressed)
            self._widgets['next'].connect("button_press_event",
                self.button_clicked, 'next')

    def add_text(self, domitem, type):
        x = domitem.getAttribute("x")
        y = domitem.getAttribute("y")
        w = domitem.getAttribute("width")
        h = domitem.getAttribute("height")
        try:
            x = int(x)
            y = int(y)
            if w: w = int(w)
            if h: h = int(h)
        except:
            c.error('UI: bad text size values:'+str(x)+' '+str(y)+' '+str(w)+' '+str(h))
            sys.exit(1)

        text = Text(x, y, w, h)
        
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
        
        text.set_wrap(domitem.getAttribute("wrap") == 'yes')

        reflect = domitem.getAttribute("reflect")
        if reflect:
            text.set_reflection(self.calc_reflect(reflect))
        
        self._widgets[type] = text

    def add_rating(self, domitem):
        x = domitem.getAttribute("x")
        y = domitem.getAttribute("y")
        w = domitem.getAttribute("width")
        h = domitem.getAttribute("height")
        try:
            x = int(x)
            y = int(y)
            if w: w = int(w)
            if h: h = int(h)
        except:
            c.error('UI: bad rating size values:'+str(x)+' '+str(y)+' '+str(w)+' '+str(h))
            sys.exit(1)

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
            self._widgets['rating'] = RatingV(x,y,w,h,spacing,
                src_star, src_nostar, src_hover, src_pressed)
        else:
            self._widgets['rating'] = RatingH(x,y,w,h,spacing,
                src_star, src_nostar, src_hover, src_pressed)

        reflect = domitem.getAttribute("reflect")
        if reflect:
            self._widgets['rating'].set_reflection(self.calc_reflect(reflect))

    def calc_reflect(self, reflect):
        #result = [gap,height,alpha]
        result = [0,0,0]
        i = 0
        for c in reflect:
            if c == '-':
                i += 1
            elif not c.isdigit():
                print 'error in reflect option'
                sys.exit(1)
            else:
                result[i] = result[i]*10 + int(c)
        if not result[1]:
            print 'error in reflect option'
            sys.exit(1)

        if not result[2]:
            result[2] = 0.5
        else:
            result[2] = result[2] / 100.0

        return result

    def get_rgba(self, color):
        if not color: return (1,1,1,1)
        return (
            int(color[1:3], 16)/255.0,
            int(color[3:5], 16)/255.0,
            int(color[5:7], 16)/255.0,
            int(color[7:9], 16)/255.0
        )

    def set_config(self, config):
        self.config = config

    def set_player(self, player):
        self.player = player

    def button_clicked(self, widget, event, button):
        if self.player:
            if button is 'prev':
                self.player.previous(None,None)
            elif button is 'play':
                self.player.play(None,None)
            elif button is 'next':
                self.player.next(None,None)
        return True

# ============================ GENERIC ITEM =========================== #
##
## Each interface item will be part of this GeneriItem class,
## everyone will have a position and a display mode
##
class GenericItem(object):
    def __init__(self, parent, domitem):
        super(GenericItem,self).__init__()
        try:
            w = domitem.getAttribute("width")
            h = domitem.getAttribute("height")
            if w: self.width = int(w)
            else: self.width = 0
            if h: self.height = int(h)
            else: self.height = 0
            self.x = int(domitem.getAttribute("x"))
            self.y = int(domitem.getAttribute("y"))

            self.src_x = self.x
            self.src_y = self.y
            self.src_width = self.width
            self.src_height = self.height
        except ValueError:
            c.error('UI: problem with sizes')
        self.parent = parent

    def draw(self, ctx):
        pass

    def resize(self, percent):
        self.x = int( self.src_x / 100.0 * percent )
        self.y = int( self.src_y / 100.0 * percent )
        self.width  = int( self.src_width  / 100.0 * percent )
        self.height = int( self.src_height / 100.0 * percent )

    def calc_reflect(self, reflect):
        #result = [gap,height,alpha]
        result = [0,0,0]
        i = 0
        for c in reflect:
            if c == '-':
                i += 1
            elif not c.isdigit():
                print 'error in reflect option'
                sys.exit(1)
            else:
                result[i] = result[i]*10 + int(c)
        if not result[1]:
            print 'error in reflect option'
            sys.exit(1)

        if not result[2]:
            result[2] = 0.5
        else:
            result[2] = result[2] / 100.0

        return result

class Text(gtk.EventBox):
    def __init__(self, x, y, width, height, text=''):
        super(Text,self).__init__()
        self.set_visible_window(False)

        self.surface = None
        self.reflect = None
        self.wrap = False
        self.chksz = [False,False]

        self.x = x
        self.y = y
        self.src_x = x
        self.src_y = y
        self.width = width
        if not width:
            self.chksz[0] = True
        if not height:
            self.chksz[1] = True
        self.height = height
        self.src_width = width
        self.src_height = height
        self.color = (1,1,1,1)
        self.shadowcolor = None
        self.maxchars = 0
        self.layout = self.create_pango_layout(text)
        self.set_font(pango.FontDescription('Liberation 12'))
        self.layout.set_wrap(pango.WRAP_WORD_CHAR)
        self.set_text(text)
        #if not 

        #self.set_size_request(self.width, self.height)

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
            self.layout.set_alignment(pango.ALIGN_LEFT)
        elif align == 'center':
            self.layout.set_alignment(pango.ALIGN_CENTER)
        elif align == 'right':
            self.layout.set_alignment(pango.ALIGN_RIGHT)

    def set_maxchars(self, maxchars):
        if maxchars >= 0:
            self.maxchars = maxchars

    def set_wrap(self, wrap):
        if wrap:
            self.wrap = True
            self.set_width(self.width)
        else:
            self.wrap = False
            self.layout.set_width(-1)

    def set_reflection(self, reflect):
        self.reflect = reflect
        self.src_reflect = reflect

    def set_text(self, text):
        if self.maxchars and len(text) > self.maxchars:
            text = text[:self.maxchars]
        self.layout.set_text(text)
        if True in self.chksz:
            w,h = self.layout.get_size()
            if self.chksz[0]:
                self.width = w / pango.SCALE
            if self.chksz[1]:
                self.height = h / pango.SCALE
        self.set_size_request(self.width, self.height)

    def do_expose_event(self, event):
        ctx = self.window.cairo_create()
        if self.shadowcolor:
            self.draw_text(ctx, self.shadowcolor, self.shadow_x + self.x,
                self.shadow_y + self.y, self.width, self.height)
        self.draw_text(ctx, self.color, self.x, self.y,
            self.width, self.height)
        if self.reflect:
            self.draw_reflect(ctx)

    def draw_text(self, ctx, color, x, y, width, height):
        ctx.save()
        ctx.translate(x,y)
        ctx.set_source_rgba(color[0], color[1], color[2], color[3])
        ctx.rectangle(0, 0, width, height)
        ctx.clip()
        ctx.show_layout(self.layout)
        ctx.reset_clip()
        ctx.restore()

    def draw_reflect(self, ctx):
        ref = cairo.ImageSurface(cairo.FORMAT_ARGB32, self.width, self.height)
        cr = gtk.gdk.CairoContext(cairo.Context(ref))
        cr.set_source_rgba(self.color[0], self.color[1], self.color[2],
            self.color[3])
        cr.rectangle(0, 0, self.width, self.height)
        cr.clip()
        cr.show_layout(self.layout)
        cr.reset_clip()

        ctx.save()
        ctx.translate(self.x, self.y + 2 * self.height + self.reflect[0])
        ctx.scale(1, -1)
        linear = cairo.LinearGradient(0 ,self.height, 0,
            self.height - self.reflect[1])
        linear.add_color_stop_rgba(0, 0, 0, 0, self.reflect[2])
        linear.add_color_stop_rgba(1, 0, 0, 0, 0)
        ctx.set_source_surface(ref)
        ctx.mask(linear)
        ctx.restore()

    def resize(self, percent):
        self.x = int( self.src_x / 100.0 * percent )
        self.y = int( self.src_y / 100.0 * percent )
        font = self.layout.get_font_description()
        font.set_size( int( self.font_size / 100 * percent ) )
        self.layout.set_font_description(font)
        w,h = self.layout.get_size()
        if not self.chksz[0]:
            self.width  = int( self.src_width  / 100.0 * percent )
        else:
            self.width = w / pango.SCALE
        if not self.chksz[1]:
            self.height = int( self.src_height / 100.0 * percent )
        else:
            self.height = h / pango.SCALE
        if self.reflect:
            self.reflect[0] = int(self.src_reflect[0] / 100.0 * percent)
            self.reflect[1] = int(self.src_reflect[1] / 100.0 * percent)
        if self.wrap and not self.chksz[0]:
            self.layout.set_width(self.width * pango.SCALE)
        self.set_size_request(self.width, self.height)

class PlayerButton(gtk.EventBox):
    def __init__(self,x,y,width,height,normal,hover=None,pressed=None):
        super(PlayerButton,self).__init__()
        self.set_visible_window(False)

        self.x = x
        self.y = y
        self.width = width
        self.height = height

        self.src_x = x
        self.src_y = y
        self.src_width = width
        self.src_height = height

        self.normal = None
        self.hover = None
        self.pressed = None
        self.current = None

        if normal and os.path.exists(normal):
            self.normal = Image(normal, x, y)
            if not self.width or not self.height:
                self.width = self.normal.get_width()
                self.height = self.normal.get_height()
                self.src_width = self.width
                self.src_height = self.height
            else:
                self.normal.resize(width=self.width, height=self.height)

            self.current = self.normal
        else:
            print 'player button error: normal not found'
            sys.exit(1)

        if hover and os.path.exists(hover):
            self.hover = Image(hover, x, y)
            self.hover.resize(width=self.width, height=self.height)

        if pressed and os.path.exists(pressed):
            self.pressed = Image(pressed, x, y)
            self.pressed.resize(width=self.width, height=self.height)

        self.set_size_request(self.width, self.height)

    def do_expose_event(self, event):
        cr = self.window.cairo_create()
        self.current.draw(cr, self.x, self.y)
        cr.paint()

    def do_button_press_event(self, event):
        if event.button == 1 and self.pressed:
            self.current = self.pressed
            self.queue_draw()

    def do_button_release_event(self, event):
        if event.button == 1 and self.pressed:
            self.current = self.normal
            self.queue_draw()

    def do_enter_notify_event(self, event):
        if self.hover:
            self.current = self.hover
            self.queue_draw()

    def do_leave_notify_event(self, event):
        if self.hover:
            self.current = self.normal
            self.queue_draw()

    def resize(self, percent):
        self.x = int( self.src_x / 100.0 * percent )
        self.y = int( self.src_y / 100.0 * percent )
        self.width  = int( self.src_width  / 100.0 * percent )
        self.height = int( self.src_height / 100.0 * percent )

        self.set_size_request(self.width, self.height)

        for e in (self.normal, self.hover, self.pressed):
            if e: e.resize(width=self.width, height=self.height)

class PlayButton(PlayerButton):
    def __init__(self, x, y, width, height, normal, hover=None,pressed=None,
            pause=None, pause_hover=None, pause_pressed=None):
        super(PlayButton,self).__init__(x, y, width, height,
            normal, hover, pressed)

        self.imgs = [
            self.normal,
            self.hover,
            self.pressed,
            None,
            None,
            None
        ]
        if pause and os.path.exists(pause):
            self.imgs[3] = Image(pause)
            self.imgs[3].resize(width=self.width, height=self.height)

        if pause_hover and os.path.exists(pause_hover):
            self.imgs[4] = Image(pause_hover)
            self.imgs[4].resize(width=self.width, height=self.height)

        if pause_pressed and os.path.exists(pause_pressed):
            self.imgs[5] = Image(pause_pressed)
            self.imgs[5].resize(width=self.width, height=self.height)

    def set_playing(self, state):
        if state:
            self.normal, self.hover, self.pressed = self.imgs[3:]
        else:
            self.normal, self.hover, self.pressed = self.imgs[:3]
        self.current = self.normal
        self.queue_draw()

    def resize(self, percent):
        PlayerButton.resize(self, percent)
        for e in self.imgs[3:]:
            if e: e.resize(width=self.width, height=self.height)
        
# =============================== RATING WIDGET ============================== #

class Rating(gtk.EventBox):
    def __init__(self, x, y, width, height, spacing,
            src_star, src_nostar, src_hover, src_pressed, number=5, rating=0):
        super(Rating,self).__init__()
        self.set_visible_window(False)

        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.spacing = spacing

        self.src_x = x
        self.src_y = y
        self.src_width = width
        self.src_height = height
        self.src_spacing = spacing
        
        self.number = number
        self.rating = rating
        self.src_rating = rating
        self.star = Image(src_star, 0, 0, width, height)
        self.star.resize(width=self.width, height=self.height)
        self.nostar = Image(src_nostar, 0, 0, width, height)
        self.nostar.resize(width=self.width, height=self.height)
        if src_hover:
            self.hover = Image(src_hover, 0, 0, width, height)
            self.hover.resize(width=self.width, height=self.height)
        else:
            self.hover = None

        if src_pressed:
            self.pressed = Image(src_pressed, 0, 0, width, height)
            self.pressed.resize(width=self.width, height=self.height)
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
        return
        cr = self.window.cairo_create()
        w = 0
        h = (self.height * (self.number-1))+(self.spacing *(self.number-2))
        for i in range(1,self.number+1):
            if i <= self.rating: img = self.current
            else: img = self.nostar
            if self.direction == 'h': img.draw(cr,self.x + w, self.y)
            else: img.draw(cr,self.x, self.y + h)
            w += self.width + self.spacing
            h -= self.height + self.spacing

    def do_button_press_event(self, event):
        if self.pressed:
            self.current = self.pressed
            self.queue_draw()
        return True

    def do_button_release_event(self, event):
        if event.x >= 0 and event.y >=0 and event.x <= self.w and event.y <= self.h:
            self.set_rating(self.check_rating(event))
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
        self.x = int( self.src_x / 100.0 * percent )
        self.y = int( self.src_y / 100.0 * percent )
        self.width  = int( self.src_width  / 100.0 * percent )
        self.height = int( self.src_height / 100.0 * percent )
        self.spacing = int( self.src_spacing / 100.0 * percent )
        self.star.resize(width=self.width, height=self.height)
        self.nostar.resize(width=self.width, height=self.height)
        if self.hover: self.hover.resize(percent)
        if self.pressed: self.pressed.resize(percent)
        self.w = self.get_width()
        self.h = self.get_height()
        self.set_size_request(self.w, self.h)

class RatingH(Rating):
    def __init__(self, x, y, width, height, spacing,
            src_star, src_nostar, src_hover, src_pressed, number=5, rating=0):
        super(RatingH, self).__init__(x, y, width, height, spacing,
            src_star, src_nostar, src_hover, src_pressed, number, rating)

    def do_expose_event(self, event):
        cr = self.window.cairo_create()
        w = 0
        for i in range(1,self.number+1):
            if i <= self.rating: img = self.current
            else: img = self.nostar
            img.draw(cr,self.x + w, self.y)
            w += self.width + self.spacing
        #return True

    def get_width(self):
        return (self.width * self.number) + (self.spacing * (self.number-1))
        
    def get_height(self):
        if self.reflect:
            return self.height + self.reflect[0] + self.reflect[1]
        else:
            return self.height

    def check_rating(self, event):
        rating = 0
        w = 0
        while event.x > w:
            rating += 1
            w += self.spacing + self.width
        return rating

    def set_reflection(self, reflect):
        self.reflect = reflect
        for img in (self.star, self.nostar, self.hover, self.pressed):
            if img: img.set_reflection(reflect)
        self.set_size_request(self.w, self.height+reflect[0]+reflect[1])

class RatingV(Rating):
    def __init__(self, x, y, width, height, spacing,
            src_star, src_nostar, src_hover, src_pressed, number=5, rating=0):
        super(RatingV, self).__init__(x, y, width, height, spacing,
            src_star, src_nostar, src_hover, src_pressed, number, rating)

    def do_expose_event(self, event):
        cr = self.window.cairo_create()
        h = (self.height * (self.number-1))+(self.spacing *(self.number-2))
        ref = True
        for i in range(1,self.number+1):
            if i <= self.rating: img = self.current
            else: img = self.nostar
            img.draw(cr,self.x, self.y + h, ref)
            h -= self.width + self.spacing
            ref = False

    def get_width(self):
        return self.width
        
    def get_height(self):
        if self.reflect:
            return (self.height * self.number) + (self.spacing * (
                self.number - 1)) + self.reflect[0] + self.reflect[1]
        else:
            return (self.height * self.number) + (self.spacing * (
                self.number - 1))

    def check_rating(self, event):
        rating = 6
        h = 0
        while event.y > h:
            rating -= 1
            h += self.spacing + self.height
        return rating

    def set_reflection(self, reflect):
        self.reflect = reflect
        for img in (self.star, self.nostar, self.hover, self.pressed):
            if img: img.set_reflection(reflect)
        self.set_size_request(self.width, self.h+reflect[0]+reflect[1])

class Image(object):
    def __init__(self, src=None, x=0, y=0, width=None, height=None, mask=None):
        super(Image,self).__init__()
        self.vector = False
        self.src = None
        self.source = None
        self.surface = None
        self.x = x
        self.y = y
        self.src_x = x
        self.src_y = y
        self.width = width
        self.height = height
        self.src_width = width
        self.src_height = height
        self.mask = None
        self.opacity = 1
        self.round = 0
        self.reflect = None
        if src:
            self.set_image(src)

    def set_image(self, src):
        if src == self.src:
            return
        if not os.path.exists(src):
            print 'file not found'
            sys.exit(1)
        self.src = src
        l = len(src)
        if src[l-3:] == 'svg':
            self.vector = True
            self.source = rsvg.Handle(file=src)
            if not self.width or not self.height:
                self.width,self.height = self.source.get_dimension_data()[:2]
        else:
            self.source = gtk.gdk.pixbuf_new_from_file(src)
            if not self.width or not self.height:
                self.width = self.source.get_width()
                self.height = self.source.get_height()
        self.paint_surface()

    def paint_surface(self):
        self.surface = cairo.ImageSurface(cairo.FORMAT_ARGB32,
                self.width, self.height)
        ctx = gtk.gdk.CairoContext(cairo.Context(self.surface))
        if self.vector:
            width, height = self.source.get_dimension_data()[:2]
            ctx.scale( float(self.width) / float(width),
                      float(self.height) / float(height))
            self.source.render_cairo(ctx)
        else:
            ctx.set_source_pixbuf(self.source.scale_simple(
                self.width, self.height, gtk.gdk.INTERP_BILINEAR), 0, 0)
            ctx.paint()

        if self.mask:
            self.apply_mask()

    def apply_mask(self):
        if self.surface:
            ctx = cairo.Context(self.surface)
            ctx.set_operator(cairo.OPERATOR_DEST_IN)
            self.mask.draw(ctx)

    def resize(self, percent=None, width=None, height=None):
        if percent:
            self.width = int(float(self.src_width) / 100.0 * float(percent))
            self.height = int(float(self.src_height) / 100.0 * float(percent))
            self.x = int(float(self.src_x) / 100.0 * float(percent))
            self.y = int(float(self.src_y) / 100.0 * float(percent))
            if self.reflect:
                self.reflect[0] = int(self.src_reflect[0] / 100.0 * percent)
                self.reflect[1] = int(self.src_reflect[1] / 100.0 * percent)
            if self.round:
                self.round = self.src_round / 100.0 * percent
        elif width and height:
            self.width = width
            self.height = height
        if self.mask:
            self.mask.resize(width=self.width, height=self.height)
        self.paint_surface()

    def _draw(self, ctx, x=None, y=None):
        if x is None:
            x = self.x
        if y is None:
            y = self.y
        ctx.set_source_surface(self.surface, x, y)
        ctx.paint_with_alpha(self.opacity)

    def draw(self,ctx, x=None, y=None, ref=True):
        if x is None:
            x = self.x
        if y is None:
            y = self.y
        if not self.surface:
            return

        ctx.translate(float(x), float(y))
        if self.round:
            self.clip_round(ctx)
        ctx.set_source_surface(self.surface)
        ctx.paint_with_alpha(self.opacity)
        ctx.translate(-float(x), -float(y))
        ctx.reset_clip()
        
        if ref and self.reflect:
            x = float(x)
            y = float(y + 2 * self.height + self.reflect[0])
            ctx.translate(x, y)
            ctx.scale(1, -1)
            if self.round:
                self.clip_round(ctx)
            linear = cairo.LinearGradient(0 ,self.height, 0,
                self.height - self.reflect[1])
            linear.add_color_stop_rgba(0, 0, 0, 0, self.reflect[2])
            linear.add_color_stop_rgba(1, 0, 0, 0, 0)
            ctx.set_source_surface(self.surface)
            ctx.mask(linear)
            ctx.reset_clip()
            ctx.scale(1, -1)
            ctx.translate(-x, -y)

    def clip_round(self,ctx,x=0,y=0):
        w = self.width
        h = self.height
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
        return self.width
    def get_height(self):
        return self.height

    def set_mask(self, mask):
        self.mask = mask
        self.mask.resize(width=self.width, height=self.height)
        self.apply_mask()

    def set_opacity(self, opacity):
        if opacity >= 0 and opacity <= 1:
            self.opacity = opacity
        else:
            raise ValueError

    def set_reflection(self, reflect):
        self.reflect = reflect
        self.src_reflect = reflect

    def set_round(self,round):
        if round > 0:
            if round > (self.width/2) or round > (self.height/2):
                return
            self.round = round
            self.src_round = round

# ============================================================================ #

gobject.type_register(PlayButton)
gobject.type_register(PlayerButton)
gobject.type_register(RatingH)
gobject.type_register(RatingV)
gobject.type_register(Text)
