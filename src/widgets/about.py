import gtk
import config

from common import _

class AboutGloobus(gtk.AboutDialog):
    def __init__(self):
        super(AboutGloobus, self).__init__()
        self.set_logo_icon_name("covergloobus")
        self.set_name("CoverGloobus")
        self.set_comments(_("CoverGloobus. See what you're listening to\n from another point of view"))
        self.set_copyright("Copyright (C) 2010. Gloobus Developers")
        self.set_version(config.VERSION + "\nRevNo: " + config.BZRNO)
        self.set_website_label("http://www.gloobus.net")
        self.set_website("http://www.gloobus.net")

        self.set_authors(
            ["Jordi Puigdellivol Hernandez <guitarboy000@gmail.com>",
             "Jaap Broekhuizen",
             "Alexandr Grigorcea <cahr.gr@gmail.com>"])

    @staticmethod
    def run():
        about = AboutGloobus()
        super(AboutGloobus, about).run()
        about.destroy()
