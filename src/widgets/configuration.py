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

import gtk
import os
import shutil

from xdg.BaseDirectory import xdg_config_home

import common
import config
import covers
import lyrics
import players
import tabs

from common import _
from common import c

ELLIPSIZE_VALS = ('cut', 'ellipsize-word', 'ellipsize-char', 'scroll', 'theme')
ELLIPSIZE_OPTIONS = (_('Cut'),
                     _('Ellipsize by word'),
                     _('Ellipsize by character'),
                     _('Scroll'),
                     _('Defined by theme'))

class Configuration(gtk.Window):

    __instance = None

    config_names = ['general', 'interface', 'theme', 'lyrics', 'mpd']
    config_tags = {
        'general' :_('General'),
        'interface' : _('Interface'),
        'theme' : _('Theme'),
        'lyrics' : _('Lyrics'),
        'mpd' : 'MPD'
    }

    @staticmethod
    def run(cg):
        if Configuration.__instance is None:
            cg.update_config()
            Configuration.__instance = Configuration(cg)
            Configuration.__instance.connect('destroy', Configuration.__clean)
        else:
            c.warning(_('Configuration is already running'))
            Configuration.__instance.present()

    @staticmethod
    def __clean(widget):
        Configuration.__instance = None

    def __init__(self, parent = None):

        gtk.Window.__init__(self)

        self._parent = parent
        #parent._window.show()

        if parent:
            self.config = parent.config
        else:
            self.config = common.config_load()
        self.themes = common.get_themes()
        #self.current_theme = self.config.get("Theme","path")
        #c.debug('Current theme: ' + self.current_theme)

        self.src_resize = self.config.getint('Window', 'resize')
        self.src_theme = self.config.get('Window', 'theme')

        self.set_title(_('CoverGloobus Configuration'))
        self.set_icon_from_file(common.ICON_PATH)

        self.set_position(gtk.WIN_POS_CENTER)

        self.notebook = gtk.Notebook()
        self.notebook.set_border_width(5)
        self.notebook.set_tab_pos(gtk.POS_LEFT)

        self.container = gtk.VBox()

        self.make_pages()
        self.make_buttons()

        self.add(self.container)
        self.show_all()

    def make_pages(self):
        self.pages = {}
        for name in self.config_names:
            method = getattr(self, 'make_'+name)
            page = method()
            label = gtk.Label(self.config_tags[name])
            valign = gtk.Alignment(0, 0, 1, 1)
            valign.add(page)
            valign.set_border_width(10)
            #valign.set_size_request(400, 300)
            self.notebook.append_page(valign, label)
            self.pages[name] = page
        #self.container.add(self.notebook)
        self.container.pack_start(self.notebook)

    def make_buttons(self):
        save = gtk.Button(stock=gtk.STOCK_SAVE)
        save.set_size_request(100,25)
        cancel = gtk.Button(stock=gtk.STOCK_CANCEL)
        cancel.set_size_request(100,25)
        save.connect('clicked', self.save_config)
        #cancel.connect("clicked", gtk.main_quit)
        cancel.connect("clicked", self.cancel)

        buttons = gtk.HBox()
        buttons.set_border_width(5)
        buttons.set_spacing(10)
        buttons.add(cancel)
        buttons.add(save)

        halign = gtk.Alignment(1, 0, 0, 0)
        halign.add(buttons)
        #self.container.add(halign)
        self.container.pack_end(halign,False)

    def make_general(self):
        box = gtk.VBox()

        LABEL_WIDTH = 140
        LABEL_HEIGHT = 30

        #============= HIDE IF INACTIVE ================ #
        self.check_autostart = gtk.CheckButton(label=_("Start CoverGloobus at login"), use_underline=False)
        self.check_autostart.set_active(self.config.getint("General", "start_at_login"))
        box.pack_start(self.check_autostart, False)

        #============= HIDE IF INACTIVE ================ #
        self.check_hide_inactive = gtk.CheckButton(label=_("Hide CoverGloobus when player is closed"), use_underline=False)
        self.check_hide_inactive.set_active(self.config.getint("General", "hide_if_inactive"))
        box.pack_start(self.check_hide_inactive, False)

        #============= SHOW STATUS ICON ================ #
        self.check_status_icon = gtk.CheckButton(label=_("Show Status Icon"), use_underline=False)
        c.debug("Show status icon:" + str(bool(self.config.get("General","show_status_icon"))))
        self.check_status_icon.set_active(self.config.getint("General","show_status_icon"))
        box.pack_start(self.check_status_icon, False)

        #=============== ENABLE DOCKY ================== #
        self.check_docky = gtk.CheckButton(label=_("Enable Covers on Docky"), use_underline=False)
        c.debug("Docky:" + str(self.config.getboolean("Docky","show")))
        self.check_docky.set_active(self.config.getboolean("Docky","show"))
        box.pack_start(self.check_docky, False)

        #=============== ENABLE DOCKY TIME ================== #
        self.check_docky_time = gtk.CheckButton(label=_("Enable Time on Docky"), use_underline=False)
        c.debug("Docky time:" + str(self.config.getboolean("Docky", "time")))
        self.check_docky_time.set_active(self.config.getboolean("Docky", "time"))
        box.pack_start(self.check_docky_time, False)

        #=============== ENABLE CUSTOM TRACK LOCATION SEARCH ================== #
        self.check_search_location = gtk.CheckButton(label=_("Search covers in tracks folder"), use_underline=False)
        c.debug("Search location:" + str(self.config.getboolean("Covers","search_location")))
        self.check_search_location.set_active(self.config.getboolean("Covers","search_location"))
        box.pack_start(self.check_search_location,False)

        #=============== ENABLE CUSTOM COVER SEARCH PATTERN ================== #
        self.check_search_custom = gtk.CheckButton(label=_("Use custom cover search pattern"), use_underline=False)
        c.debug("Search custom:" + str(self.config.getboolean("Covers","search_custom")))
        self.check_search_custom.set_active(self.config.getboolean("Covers","search_custom"))
        box.pack_start(self.check_search_custom,False)

        box_pattern = gtk.HBox()
        label_pattern = gtk.Label(_("Pattern:"))
        label_pattern.set_alignment(0,0.5)
        label_pattern.set_size_request(LABEL_WIDTH,LABEL_HEIGHT)
        self.entry_pattern = gtk.Entry()
        self.entry_pattern.set_has_tooltip(True)
        self.entry_pattern.set_text(self.config.get("Covers","search_pattern"))
        box_pattern.pack_start(label_pattern, False)
        box_pattern.pack_start(self.entry_pattern)
        box.pack_start(box_pattern,False)

        #=============== ENABLE COVERS DOWNLOADING ================== #
        self.check_coverload = gtk.CheckButton(label=_("Download missing covers from the internet"), use_underline=False)
        c.debug("Download covers:" + str(self.config.getboolean("Covers","download")))
        self.check_coverload.set_active(self.config.getboolean("Covers","Download"))
        box.pack_start(self.check_coverload, False)

        #=================== COVER SEARCH ENGINES ================== #
        box_covers = gtk.HBox()
        label_covers = gtk.Label(_("Cover search:"))
        label_covers.set_alignment(0,0.5)
        label_covers.set_size_request(LABEL_WIDTH,LABEL_HEIGHT)
        self.entry_covers = gtk.combo_box_new_text()
        #self.entry_covers.set_has_tooltip(True)
        cvs = sorted([k.__name__ for k in covers.GenericCover.load()])
        current = self.config.get("Covers","search_engine")
        for i in range(len(cvs)):
            self.entry_covers.append_text(cvs[i])
            if cvs[i] == current:
                self.entry_covers.set_active(i)
                c.debug("Active covers search:" + cvs[i])
        box_covers.pack_start(label_covers,False)
        box_covers.pack_start(self.entry_covers)
        box.pack_start(box_covers,False)

        self.check_covers_try_all = gtk.CheckButton(label=_("Try all cover searchers"), use_underline=False)
        self.check_covers_try_all.set_active(self.config.getboolean("Covers","try_all"))
        box.pack_start(self.check_covers_try_all,False)

        #=================== PLAYER ================== #
        box_player = gtk.HBox()
        label_player = gtk.Label(_("Player:"))
        label_player.set_alignment(0,0.5)
        label_player.set_size_request(LABEL_WIDTH,LABEL_HEIGHT)
        self.entry_player = gtk.combo_box_new_text()
        self.entry_player.set_has_tooltip(True)
        pls = players.get_players()
        current = self.config.get("General","player")
        for i in range(len(pls)):
            self.entry_player.append_text(pls[i])
            if pls[i] == current:
                self.entry_player.set_active(i)
                c.debug("Active:" + pls[i])
        self.entry_player.connect("changed", self.player_entry_changed)
        box_player.pack_start(label_player,False)
        box_player.pack_start(self.entry_player)
        box.pack_start(box_player,False)

        p_info = players.get_info(current)
        self.entry_player.set_tooltip_text(p_info)

        return box

    def make_interface(self):
        #table = gtk.Table(10, 2, True)
        #table.set_col_spacings(10)
        window_box = gtk.VBox()

        LABEL_WIDTH = 140
        LABEL_HEIGHT = 30

        #================= X START POS ================= #
        box = gtk.HBox()
        label = gtk.Label(_("Start Position x:"))
        label.set_alignment(0,0.5)
        label.set_size_request(LABEL_WIDTH,LABEL_HEIGHT)
        self.entry_pos_x = gtk.Entry(5)
        self.entry_pos_x.set_text(self.config.get('Window','x'))
        box.pack_start(label, False)
        box.pack_start(self.entry_pos_x)
        window_box.pack_start(box, False)

        #================= Y START POS ================= #
        box = gtk.HBox()
        label = gtk.Label(_("Start Position y:"))
        label.set_alignment(0,0.5)
        label.set_size_request(LABEL_WIDTH,LABEL_HEIGHT)
        self.entry_pos_y = gtk.Entry(5)
        self.entry_pos_y.set_text(self.config.get('Window','y'))
        box.pack_start(label, False)
        box.pack_start(self.entry_pos_y)
        window_box.pack_start(box, False)

        #=============== ALLWAYS ON TOP ================== #
        self.check_ontop = gtk.CheckButton(label=_("Always on top"), use_underline=False)
        c.debug("On Top:" + str(self.config.getboolean("Window","ontop")))
        self.check_ontop.set_active(self.config.getboolean("Window","ontop"))
        window_box.pack_start(self.check_ontop, False)

        #============= STICK TO DESKTOP ================ #
        self.check_stick = gtk.CheckButton(label=_("Stick to Desktop"), use_underline=False)
        c.debug("Stick to desktop:" + str(self.config.getboolean("Window","stick")))
        self.check_stick.set_active(self.config.getboolean("Window","stick"))
        window_box.pack_start(self.check_stick, False)

        #============= SHOW BACKGROUND ================= #
        self.check_background = gtk.CheckButton(label=_("Show Background"), use_underline=False)
        c.debug("Show background:" + str(bool(self.config.get("Window", "show_background"))))
        self.check_background.set_active(self.config.getint("Window", "show_background"))
        window_box.pack_start(self.check_background, False)

#        #============== BACKGROUND OPACITY ============== #
#        box = gtk.HBox()
#        label = gtk.Label(_("Background opacity:"))
#        label.set_alignment(0,0.5)
#        label.set_size_request(LABEL_WIDTH,LABEL_HEIGHT)
#        adjustment = gtk.Adjustment(self.config.getfloat("Window","background_opacity"), 0.1, 1, 0.1, 0.1)
#        self.spin_opacity = gtk.SpinButton(adjustment, 0.1, 1)
#        box.pack_start(label, False)
#        box.pack_start(self.spin_opacity)
#        window_box.pack_start(box, False)

        #============== BACKGROUND COLOR ============== #
        box = gtk.HBox()
        label = gtk.Label(_("Background color:"))
        label.set_alignment(0,0.5)
        label.set_size_request(LABEL_WIDTH,LABEL_HEIGHT)
        self.color = gtk.ColorButton()
        try:
            color = gtk.gdk.color_parse(self.config.get("Window","background_color"))
            self.color.set_color(color)
            alpha = self.config.getfloat("Window","background_opacity") * 65535.0
            self.color.set_alpha(int(alpha))
        except:
            pass
        self.color.set_use_alpha(True)

        box.pack_start(label, False)
        box.pack_start(self.color)
        window_box.pack_start(box, False)

        #============== WINDOW RESIZE ============== #
        box = gtk.HBox()
        label = gtk.Label(_("Resize window:"))
        label.set_alignment(0,0.5)
        label.set_size_request(LABEL_WIDTH,LABEL_HEIGHT)
        init = self.config.getint('Window', 'resize')
        adjustment = gtk.Adjustment(init, 1, 500, 5, 1)
        self.spin_resize = gtk.SpinButton(adjustment)
        self.spin_resize.connect('value-changed', self.window_resize)
        box.pack_start(label, False)
        box.pack_start(self.spin_resize)
        window_box.pack_start(box, False)

        #=================== LONG TEXT ================== #
        box = gtk.HBox()
        label = gtk.Label(_("Long text:"))
        label.set_alignment(0,0.5)
        label.set_size_request(LABEL_WIDTH, LABEL_HEIGHT)
        self.entry_long_text = gtk.combo_box_new_text()
        #self.entry_long_text.set_has_tooltip(True)
        current = self.config.get('Window', 'long_text')
        for i in range(len(ELLIPSIZE_VALS)):
            self.entry_long_text.append_text(ELLIPSIZE_OPTIONS[i])
            if current == ELLIPSIZE_VALS[i]:
                self.entry_long_text.set_active(i)
        box.pack_start(label, False)
        box.pack_start(self.entry_long_text)
        window_box.pack_start(box, False)

        return window_box

    def make_theme(self):
        theme_box = gtk.VBox()

        LABEL_WIDTH = 140
        LABEL_HEIGHT = 30

        box = gtk.HBox()
        label = gtk.Label(_("Theme:"))
        label.set_alignment(0,0.5)
        label.set_size_request(LABEL_WIDTH,LABEL_HEIGHT)
        self.entry_theme = gtk.combo_box_new_text()
        for theme in self.themes:
            self.entry_theme.append_text(theme.name)
            if theme.path == self.src_theme:
                self.entry_theme.set_active(self.themes.index(theme))
                c.debug("Active: " + theme.name)

        self.entry_theme.connect('changed', self.theme_changed)

        box.pack_start(label,False)
        box.pack_start(self.entry_theme)
        theme_box.pack_start(box,False)

        self.image = gtk.Image()
        self.change_theme(self)
        self.entry_theme.connect('changed',self.change_theme)
        align = gtk.Alignment(0.5, 0.5, 1, 1)
        align.add(self.image)
        theme_box.pack_start(align)

        return theme_box

    def make_lyrics(self):
        lyrics_box = gtk.VBox()

        LABEL_WIDTH = 140
        LABEL_HEIGHT = 30

        #=================== LYRICS ================== #
        box = gtk.HBox()
        label = gtk.Label(_("Lyric Engine:"))
        label.set_alignment(0,0.5)
        label.set_size_request(LABEL_WIDTH,LABEL_HEIGHT)
        self.entry_lyrics = gtk.combo_box_new_text()
        self.entry_lyrics.set_size_request(200,30)
        engines = sorted([k.__name__ for k in lyrics.GenericLyric.load()])
        current = self.config.get("Lyrics","lyrics_source")
        for i in range(len(engines)):
            self.entry_lyrics.append_text(engines[i])
            if engines[i] == current:
                self.entry_lyrics.set_active(i)
                c.debug("Active:" + engines[i])
        box.pack_start(label,False)
        box.pack_start(self.entry_lyrics)
        lyrics_box.pack_start(box,False)

        #=================== TABS ================== #
        box = gtk.HBox()
        label = gtk.Label(_("Tab Engine:"))
        label.set_alignment(0,0.5)
        label.set_size_request(LABEL_WIDTH,LABEL_HEIGHT)
        self.entry_tabs = gtk.combo_box_new_text()
        self.entry_tabs.set_size_request(200,30)
        engines = sorted([k.__name__ for k in tabs.GenericTab.load()])
        current = self.config.get("Lyrics","tabs_source")
        for i in range(len(engines)):
            self.entry_tabs.append_text(engines[i])
            if engines[i] == current:
                self.entry_tabs.set_active(i)
                c.debug("Active:" + engines[i])
        box.pack_start(label,False)
        box.pack_start(self.entry_tabs)
        lyrics_box.pack_start(box,False)

        self.check_lyrics_try_all = gtk.CheckButton(label=_("Try other engines if nothing found"), use_underline=False)
        self.check_lyrics_try_all.set_active(self.config.getboolean("Lyrics","try_all"))
        lyrics_box.pack_start(self.check_lyrics_try_all,False)

        #=================== WINDOW TARGET ================== #
        self.lyric_window_targets = [
            ('new'     , 'New window'),
            ('separate', 'Separate windows'),
            ('shared'  , 'Same window')
        ]
        box = gtk.HBox()
        label = gtk.Label(_("Open lyrics and tabs in:"))
        label.set_alignment(0,0.5)
        label.set_size_request(LABEL_WIDTH,LABEL_HEIGHT)
        self.entry_lyric_window = gtk.combo_box_new_text()
        self.entry_lyric_window.set_size_request(200,30)
        current = self.config.get("Lyrics","window")
        i = 0
        for entry in self.lyric_window_targets:
            self.entry_lyric_window.append_text(entry[1])
            if entry[0] == current:
                self.entry_lyric_window.set_active(i)
            i = i + 1
        box.pack_start(label,False)
        box.pack_start(self.entry_lyric_window)
        lyrics_box.pack_start(box,False)

        self.check_lyrics_widget = gtk.CheckButton(label=_("Show lyrics windows as widget"), use_underline=False)
        self.check_lyrics_widget.set_active(self.config.getboolean("Lyrics","widget"))
        lyrics_box.pack_start(self.check_lyrics_widget,False)

        self.check_lyrics_refresh = gtk.CheckButton(label=_("Refresh lyrics/tabs when song changes"), use_underline=False)
        self.check_lyrics_refresh.set_active(self.config.getboolean("Lyrics","refresh"))
        lyrics_box.pack_start(self.check_lyrics_refresh,False)

        self.check_lyrics_cache = gtk.CheckButton(label=_("Cache lyrics/tabs"), use_underline=False)
        self.check_lyrics_cache.set_active(self.config.getboolean("Lyrics","cache"))
        lyrics_box.pack_start(self.check_lyrics_cache,False)

        #=================== LYRICS FLY KEY ================== #
#        box = gtk.HBox()
#        label = gtk.Label(_("LyricsFly.com API key:"))
#        label.set_alignment(0,0.5)
#        label.set_size_request(LABEL_WIDTH, LABEL_HEIGHT)
#        self.entry_lyricsfly_key = gtk.Entry()
#        #self.entry_lyricsfly_key.set_has_tooltip(True)
#        self.entry_lyricsfly_key.set_text(self.config.get("Lyrics","lyricsfly_key"))
#        box.pack_start(label, False)
#        box.pack_start(self.entry_lyricsfly_key)
#        lyrics_box.pack_start(box, False)

        return lyrics_box

    def make_mpd(self):
        mpd_box = gtk.VBox()

        LABEL_WIDTH = 140
        LABEL_HEIGHT = 30

        box = gtk.HBox()
        label = gtk.Label(_("Host:"))
        label.set_alignment(0,0.5)
        label.set_size_request(LABEL_WIDTH,LABEL_HEIGHT)
        self.entry_mpd_host = gtk.Entry()
        self.entry_mpd_host.set_text(self.config.get('MPD','host'))
        box.pack_start(label,False)
        box.pack_start(self.entry_mpd_host)
        mpd_box.pack_start(box,False)

        box = gtk.HBox()
        label = gtk.Label(_("Port:"))
        label.set_alignment(0,0.5)
        label.set_size_request(LABEL_WIDTH,LABEL_HEIGHT)
        self.entry_mpd_port = gtk.Entry()
        self.entry_mpd_port.set_text(self.config.get('MPD','port'))
        box.pack_start(label,False)
        box.pack_start(self.entry_mpd_port)
        mpd_box.pack_start(box,False)

        box = gtk.HBox()
        label = gtk.Label(_("Password:"))
        label.set_alignment(0,0.5)
        label.set_size_request(LABEL_WIDTH,LABEL_HEIGHT)
        self.entry_mpd_pass = gtk.Entry()
        self.entry_mpd_pass.set_text(self.config.get('MPD','password'))
        box.pack_start(label,False)
        box.pack_start(self.entry_mpd_pass)
        mpd_box.pack_start(box,False)

        box = gtk.HBox()
        label = gtk.Label(_("Library:"))
        label.set_alignment(0,0.5)
        label.set_size_request(LABEL_WIDTH,LABEL_HEIGHT)
        self.entry_mpd_path = gtk.Entry()
        self.entry_mpd_path.set_text(self.config.get('MPD','path'))
        box.pack_start(label,False)
        box.pack_start(self.entry_mpd_path)
        mpd_box.pack_start(box,False)

        return mpd_box

    # ====================================================================== #
    def change_theme(self,widget):
        width = 375
        height = 250
        try:
            pic = gtk.gdk.pixbuf_new_from_file(
                self.themes[self.entry_theme.get_active()].path +
                "/screenshot.png")
        except:
            pic = gtk.gdk.pixbuf_new_from_file(common.ABS_PATH +
                "/themes/noscreenshot.png")

        resize = False
        ratio = 0
        w = pic.get_width()
        h = pic.get_height()
        if w > width:
            ratio = float(w) / float(width)
        if h > height:
            r = float(h) / float(height)
            if r > ratio:
                ratio = r
        if ratio:
            pic = pic.scale_simple(int(w/ratio), int(h/ratio), gtk.gdk.INTERP_BILINEAR)
        self.image.set_from_pixbuf(pic)

    def player_entry_changed(self, widget):
        name = widget.get_active_text()
        info = players.get_info(name)
        self.entry_player.set_tooltip_text(info)

    def save_config(self,button):
        c.info(_('Saving new configuration'))
        c.debug("x:" + self.entry_pos_x.get_text())
        c.debug("y:" + self.entry_pos_y.get_text())
#        c.debug("Theme:" + self.entry_theme.get_active_text())
#        c.debug("Player:" + self.entry_player.get_active_text())
#        c.debug("Lyrics:" + self.entry_lyrics.get_active_text())
#        c.debug("Tabs:" + self.entry_tabs.get_active_text())
#        c.debug("Ontop:" + str(int(self.check_ontop.get_active())))
#        c.debug("Docky:" + str(int(self.check_docky.get_active())))
#        c.debug("Stick to desktop:" + str(int(self.check_stick.get_active())))
#        c.debug("Show status icon:" + str(int(self.check_status_icon.get_active())))
#        c.debug("Show background:" + str(int(self.check_background.get_active())))
#        c.debug("Background opacity:" + str(self.spin_opacity.get_value()))

        # General
        self.config.set('General', 'start_at_login', str(int(self.check_autostart.get_active())))
        self.config.set('General', 'hide_if_inactive', str(int(self.check_hide_inactive.get_active())))
        self.config.set('General', 'show_status_icon', str(int(self.check_status_icon.get_active())))
        self.config.set('General', 'player', self.entry_player.get_active_text())

        # Covers
        self.config.set('Covers', 'search_location', str(int(self.check_search_location.get_active())))
        self.config.set('Covers', 'search_custom', str(int(self.check_search_custom.get_active())))
        self.config.set('Covers', 'search_pattern', self.entry_pattern.get_text())
        self.config.set('Covers', 'download', str(int(self.check_coverload.get_active())))
        self.config.set('Covers', 'search_engine', self.entry_covers.get_active_text())
        self.config.set('Covers', 'try_all', str(int(self.check_covers_try_all.get_active())))

        # Docky
        self.config.set('Docky', 'show', str(int(self.check_docky.get_active())))
        self.config.set('Docky', 'time', str(int(self.check_docky_time.get_active())))


        # MPD
        self.config.set('MPD', 'host', self.entry_mpd_host.get_text())
        self.config.set('MPD', 'port', self.entry_mpd_port.get_text())
        self.config.set('MPD', 'password', self.entry_mpd_pass.get_text())
        self.config.set('MPD', 'path', self.entry_mpd_path.get_text())

        # Lyrics / tabs
        self.config.set('Lyrics', 'lyrics_source', self.entry_lyrics.get_active_text())
        self.config.set('Lyrics', 'tabs_source', self.entry_tabs.get_active_text())
        self.config.set('Lyrics', 'try_all', str(int(self.check_lyrics_try_all.get_active())))
        self.config.set('Lyrics', 'window', self.lyric_window_targets[self.entry_lyric_window.get_active()][0])
        self.config.set('Lyrics', 'widget', str(int(self.check_lyrics_widget.get_active())))
        self.config.set('Lyrics', 'refresh', str(int(self.check_lyrics_refresh.get_active())))
        self.config.set('Lyrics', 'cache', str(int(self.check_lyrics_cache.get_active())))
        #self.config.set('Lyrics', 'lyricsfly_key', self.entry_lyricsfly_key.get_text())

        # Window
        self.config.set('Window', 'theme', self.themes[self.entry_theme.get_active()].path)
        self.config.set('Window', 'x', self.entry_pos_x.get_text())
        self.config.set('Window', 'y', self.entry_pos_y.get_text())
        self.config.set('Window', 'ontop', str(int(self.check_ontop.get_active())))
        self.config.set('Window', 'stick', str(int(self.check_stick.get_active())))
        self.config.set('Window', 'resize', str(int(self.spin_resize.get_value())))
        self.config.set('Window', 'show_background', str(int(self.check_background.get_active())))
        #self.config.set('Window', 'background_opacity', str(self.spin_opacity.get_value()))
        self.config.set('Window', 'background_opacity', str(self.color.get_alpha()/65535.0))
        self.config.set('Window', 'background_color', str(self.color.get_color()))

        self.config.set('Window', 'long_text', ELLIPSIZE_VALS[self.entry_long_text.get_active()])

        self.config.save()

        self.set_autostart(self.check_autostart.get_active())

        if self._parent:
            self._parent.init()
            self.destroy()
        else:
            gtk.main_quit()

    def cancel(self, widget=None):
        if not self._parent:
            gtk.main_quit()
        else:
            self._parent._window.init(self.src_theme)
            self._parent._window.scale(self.src_resize)
            self.destroy()

    def window_resize(self, widget):
        percent = int(widget.get_value())
        self._parent._window.scale(percent)

    def theme_changed(self, widget):
        if self._parent:
            self._parent._window.init(self.themes[widget.get_active()].path)
            self._parent._window.move(
                int(self.entry_pos_x.get_text()),
                int(self.entry_pos_y.get_text())
            )
        self.spin_resize.set_value(100)

    def set_autostart(self, autostart):
        autostart_dir = os.path.join(xdg_config_home, 'autostart')
        autostart_path = os.path.join(autostart_dir, 'covergloobus.desktop')
        desktop_file = os.path.join(config.datadir, 'applications', 'covergloobus.desktop')

        if autostart:
            if not os.path.exists(autostart_dir):
                os.mkdir(autostart_dir)
            if os.path.isdir(autostart_dir) and not os.path.exists(autostart_path):
                if hasattr(os, "symlink"):
                    os.symlink(desktop_file, autostart_path)
                else:
                    shutil.copyfile(desktop_file, autostart_path)
        else:
            if os.path.isfile(autostart_path):
                os.remove(autostart_path)
