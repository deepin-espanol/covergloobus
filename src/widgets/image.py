import cairo
import glib
import gobject
import gtk
import os
import sys
import rsvg

from widgets import Rectangle

class Image(object):
    size = None
    path = None
    pixbuf = None
    opacity = 1
    reflect = None
    reflect_mask = None
    crop = None
    round = 0
    src_round = 0
    mask_path = None
    mask = None

    def __init__(self, size, path=None):
        self.size = size
        if path:
            self.set_image(path)

    def set_image(self, path):
        if not path:
            self.path = None
            self.pixbuf = None
            return True
        if path == self.path:
            return False
        if not os.path.exists(path):
            print 'file not found' # TODO: improve this?
            sys.exit(1)

        try:
            info, w, h = gtk.gdk.pixbuf_get_file_info(path)
            if not self.size.width:
                self.size.set_width(w)
            if not self.size.height:
                self.size.set_height(h)

            self.pixbuf = gtk.gdk.pixbuf_new_from_file_at_scale(path,
                self.size.width, self.size.height, False)
        except glib.GError as error:
            c.warning(_("Error loading image file.") + " " + error.message)
            return False
        except:
            c.warning(_("Error loading image file."))
            return False
        self.path = path
        return True

    def resize(self, percent=None, full=True):
        percent = float(percent)
        if full:
            self.size.resize(percent)
            #if self.reflect: self.reflect.resize(percent)
        #if self.round: self.round = self.src_round / 100.0 * percent
        if self.path:
            self.pixbuf = gtk.gdk.pixbuf_new_from_file_at_scale(self.path,
                self.size.width, self.size.height, False)
        if self.crop:
            self.crop.resize(percent)
        if self.mask_path:
            self.draw_mask()

    def get_width(self):
        return self.size.width

    def get_height(self):
        return self.size.height

    def set_opacity(self, opacity):
        if opacity >= 0 and opacity <= 1:
            self.opacity = opacity
        else:
            raise ValueError

    def set_reflection(self, reflect):
        self.reflect = reflect
        self.draw_reflection()

    def set_round(self,round):
        if round > 0:
            if round > (self.size.width/2) or round > (self.size.height/2):
                return
            self.round = round
            self.src_round = round

    def set_crop(self, x, y, w, h):
        self.crop = Rectangle(x, y, w, h)

    def set_mask(self, path):
        if not path:
            self.mask_path = None
            self.mask = None
        if path != self.mask_path:
            self.mask_path = path
            self.draw_mask()

    def draw_mask(self):
        mask = gtk.gdk.pixbuf_new_from_file_at_scale(self.mask_path,
            self.size.width, self.size.height, False)
        self.mask = cairo.ImageSurface(cairo.FORMAT_ARGB32,
            self.size.width, self.size.height)
        cr = gtk.gdk.CairoContext(cairo.Context(self.mask))
        cr.set_source_pixbuf(mask, 0, 0)
        cr.paint_with_alpha(self.opacity)
        if self.reflect:
            self.draw_reflection()

    def draw_reflection(self):
        self.reflect_mask = cairo.ImageSurface(cairo.FORMAT_ARGB32,
            self.size.width, self.size.height)
        linear = cairo.LinearGradient(0 ,self.size.height, 0,
            self.size.height - self.reflect.height)
        linear.add_color_stop_rgba(0, 0, 0, 0, self.reflect.alpha)
        linear.add_color_stop_rgba(1, 0, 0, 0, 0)
        cr = gtk.gdk.CairoContext(cairo.Context(self.reflect_mask))
        cr.set_source(linear)
        if self.mask:
            cr.mask_surface(self.mask)
        else:
            cr.paint_with_alpha(self.opacity)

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

    def draw(self, ctx, x=None, y=None, ref=True):
        if not self.pixbuf:
            return

        if x is None:
            x = self.size.x
        if y is None:
            y = self.size.y

        ctx.save()
        ctx.translate(float(x), float(y))
        ctx.set_source_pixbuf(self.pixbuf, 0, 0)
        if self.round:
            self.clip_round(ctx)
        if self.crop:
            ctx.rectangle(self.crop)
            ctx.clip()
        if self.mask:
            ctx.mask_surface(self.mask)
        else:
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
            if self.crop:
                ctx.rectangle(self.crop)
                ctx.clip()
            #linear = cairo.LinearGradient(0 ,self.size.height, 0,
                #self.size.height - self.reflect.height)
            #linear.add_color_stop_rgba(0, 0, 0, 0,
                #self.reflect.alpha * self.opacity)
            #linear.add_color_stop_rgba(1, 0, 0, 0, 0)
            ctx.set_source_pixbuf(self.pixbuf, 0, 0)
            #ctx.mask(linear)
            ctx.mask_surface(self.reflect_mask)
            ctx.restore()

class Cover(gtk.EventBox):
    cover = None
    nocover = None

    def __init__(self, size, cover=None, nocover=None):
        super(Cover, self).__init__()
        self.set_visible_window(False)

        self.size = size
        self.cover = Image(size, cover)
        if nocover:
            self.nocover = Image(size, nocover)

        self.set_size_request(self.size.width, self.size.height)

    def set_cover(self, cover):
        self.cover.set_image(cover)
        self.queue_draw()

    def do_expose_event(self, event):
        cr = self.window.cairo_create()
        if self.cover.path:
            self.cover.draw(cr)
        elif self.nocover:
            self.nocover.draw(cr)

    def resize(self, percent):
        self.size.resize(percent)
        self.set_size_request(self.size.width, self.size.height)
        self.cover.resize(percent, False)
        if self.nocover:
            self.nocover.resize(percent, False)

gobject.type_register(Cover)
