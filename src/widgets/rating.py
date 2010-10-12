import gobject
import gtk

from widgets.image import Image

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

    def set_rating(self, rating, tmp=False):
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


gobject.type_register(RatingH)
gobject.type_register(RatingV)
