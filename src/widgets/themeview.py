import gobject
import gtk
import os

from common import ABS_PATH

THEMES_COL_NAME = 0
THEMES_COL_PIXBUF = 1
THEMES_COL_PATH = 2

THEME_SCREENSHOT_SIZE = 128

class ThemeView(gtk.VBox):
    __gsignals__ = {
        'theme-changed': (gobject.SIGNAL_RUN_LAST, gobject.TYPE_NONE, (str, )),
    }

    _selected = None
    _themes = None

    def __init__(self):
        super(ThemeView, self).__init__()
        self._store = gtk.ListStore(str, gtk.gdk.Pixbuf, str)
        self._store.set_sort_column_id(THEMES_COL_NAME, gtk.SORT_ASCENDING)

        self._view = gtk.IconView(self._store)
        self._view.set_selection_mode(gtk.SELECTION_SINGLE)
        self._view.set_text_column(THEMES_COL_NAME)
        self._view.set_pixbuf_column(THEMES_COL_PIXBUF)
        self._view.set_columns(1)
        self._view.connect('realize', self.on_realize)

        sw = gtk.ScrolledWindow()
        sw.set_policy(gtk.POLICY_AUTOMATIC, gtk.POLICY_AUTOMATIC)
        sw.add(self._view)

        self.pack_start(sw)

        self._noscreenshot = gtk.gdk.pixbuf_new_from_file_at_size(ABS_PATH + \
                                                    '/themes/noscreenshot.png',
                                                    THEME_SCREENSHOT_SIZE,
                                                    THEME_SCREENSHOT_SIZE)

    def on_selection_changed(self, widget):
        path, junk = widget.get_cursor()
        it = self._store.get_iter(path)
        path = self._store.get_value(it, THEMES_COL_PATH)
        self._selected = path
        self.emit('theme-changed', path)

    def set_themes(self, themes):
        self._store.clear()

        for path in themes:
            name = os.path.basename(path)
            self._store.append([name, self._noscreenshot, path])

    def set_selected(self, path):
        self._selected = path

    def get_selected(self):
        return self._selected

    def on_realize(self, widget):
        it = self._store.get_iter_root()
        while it:
            path = self._store.get_value(it, THEMES_COL_PATH)
            if os.path.exists(path + "/screenshot.png"):
                pixbuf = gtk.gdk.pixbuf_new_from_file_at_size(path + \
                                                        "/screenshot.png",
                                                        THEME_SCREENSHOT_SIZE,
                                                        THEME_SCREENSHOT_SIZE)
                self._store.set_value(it, THEMES_COL_PIXBUF, pixbuf)
            if self._selected == self._store.get_value(it, THEMES_COL_PATH):
                select = self._store.get_path(it)
                self._view.select_path(select)
                self._view.scroll_to_path(select, True, 0.5, 0.5)
            it = self._store.iter_next(it)
            while gtk.events_pending():
                gtk.main_iteration()
        self._view.connect('selection-changed', self.on_selection_changed)
        self._view.set_item_width(self._view.get_allocation().width - 32)

gobject.type_register(ThemeView)
