import cairo
import gobject
import gtk
import pango

class Text(gtk.EventBox):
    _scroll = False
    _ellipsize = False

    _scroll_id = 0

    _offset_x = 0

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

    def set_ellipsize(self, ellipsize):
        self._ellipsize = ellipsize

    def set_scroll(self, scroll):
        self._scroll = scroll

    def set_text(self, text):
#        if self.maxchars:
#            text = text.decode('utf-8')
#            if len(text) > self.maxchars:
#                text = text[:self.maxchars] + '...'
#            text = text.encode('utf-8')

        self.layout.set_text(text)
        #ext = self.layout.get_pixel_extents()
        #w = ext[1][0] + ext[1][2]
        #h = ext[1][1] + ext[1][3]
        w, h = self.layout.get_pixel_size()
        if self._ellipsize and w > self.size.width:
            self._ellipsize_text()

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
#        self.surface = cairo.ImageSurface(cairo.FORMAT_ARGB32,
#            self.size.width, self.size.height)
        if self.size.width > w:
            w = self.size.width
        if self.size.height > h:
            h = self.size.height
        self.surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        ctx = gtk.gdk.CairoContext(cairo.Context(self.surface))
        if self.shadowcolor:
            self.draw_text(ctx, self.shadowcolor,
                x + self.shadow_x, y + self.shadow_y)
        self.draw_text(ctx, self.color, x, y)

        if self._scroll and not self.wrap and w > self.size.width:
            self._scroll_id = gobject.timeout_add(50, self._scroll_text)
            self._offset_x = 0
        elif self._scroll_id:
            gobject.source_remove(self._scroll_id)
            self._scroll_id = 0

        self.queue_draw()

    def do_expose_event(self, event):
        ctx = self.window.cairo_create()
        ctx.rectangle(self.size.x, self.size.y,
            self.size.width, self.size.height)
        ctx.clip()
        if self._scroll_id:
            x = self.size.x + self._offset_x
            while x < (self.size.x +  self.size.width):
                ctx.set_source_surface(self.surface, x, self.size.y)
                ctx.paint()
                x += self.surface.get_width() + 40
        else:
            ctx.set_source_surface(self.surface, self.size.x, self.size.y)
            ctx.paint()

#    def draw(self, cr):
#        cr.rectangle(self.size.x,self.size.y, self.size.width,self.size.height)
#        cr.clip()
#        cr.set_source_surface(self.surface, self.size.x, self.size.y)
#        cr.paint()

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

    def _scroll_text(self):
        self._offset_x -= 1
        if self._offset_x >= self.surface.get_width():
            self._offset_x += self.surface.get_width()
        self.queue_draw()
        return True

    def _ellipsize_text(self):
        text = self.layout.get_text()
        pos = len(text)
        pos = text.rfind(' ',0, pos)
        while pos > 0:
            tmp = text[0:pos] + '...'
            self.layout.set_text(tmp)
            w, h = self.layout.get_pixel_size()
            if w < self.size.width:
                pos = -1
            else:
                pos = text.rfind(' ',0, pos)

class Timer(Text):
    def set_time(self, time):
        self.set_text('%02d:%02d' % (time/60, time%60))



gobject.type_register(Text)
gobject.type_register(Timer)
