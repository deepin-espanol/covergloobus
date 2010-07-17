import gtk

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
