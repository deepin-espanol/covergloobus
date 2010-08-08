#!/usr/bin/env python

#  CoverGloobus by BadChoice <guitarboy000@gmail.com>
#  - Reused a lot of code from NowPlaying Screenlet done by Magicrobomonkey and modified by Vrunner
#
# INFO:
# - a simple viewer for currently playing and lyrics searcher
# - Webpage: http://launchpad.net/covergloobus
# - Blog:    http://gloobus.wordpress.com
# - Donate:  guitarboy000@gmail.com via PayPal
#
# TODO:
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

import ConfigParser
import dbus
import os
import sys

import pygtk
pygtk.require('2.0')

import cairo
import gobject
import gtk
import pango

from dbus.mainloop.glib import DBusGMainLoop

import common
import config
import docky
import ui
import WEBServices

from common import c
from common import _
from coversearch import CoverSearch
from lyricsearch import LyricSearch
from widgets.about import AboutGloobus
from widgets.window import CoverWindow

if gtk.pygtk_version < (2,10,0):
    c.error("PyGtk 2.10.0 or later required")
    raise SystemExit

class CoverGloobus(gobject.GObject):
    __gsignals__ = {
        'track-changed'  : (gobject.SIGNAL_RUN_LAST,
                            gobject.TYPE_NONE, (gobject.TYPE_PYOBJECT,)),
        'state-changed'  : (gobject.SIGNAL_RUN_LAST,
                            gobject.TYPE_NONE, (str,)),
        'cover-changed'  : (gobject.SIGNAL_RUN_LAST,
                            gobject.TYPE_NONE, (str,)),
        'time-changed'   : (gobject.SIGNAL_RUN_LAST,
                            gobject.TYPE_NONE, (int,)),
        'player-changed' : (gobject.SIGNAL_RUN_LAST,
                            gobject.TYPE_NONE, (gobject.TYPE_PYOBJECT,)),
    }
    config       = None
    conf_window  = None
    dbus_iface   = None
    dock         = None
    lyrics       = None
    covers       = None
    menu         = None
    player       = None
    statusIcon   = None
    track        = None
    win          = None
    time         = 0
    timer_id     = None
    timers       = []
    cover = None

    _timers      = 0

    def main(self):
        self.set_pid()
        self.init_dbus() # Start dbus
        #self.init() #Init configurations
        gobject.idle_add(self.async_init)

        return gtk.main()

    def set_pid(self):
        f = open('/tmp/covergloobus.pid', 'w')
        f.truncate()
        f.write(str(os.getpid()))
        f.close()

    # =============================== INIT  ================================ #
    def async_init(self):
        self.init()
        return False

    def init(self):
        if not self.config:
            self.config = common.config_load()
        self.k_ctrl = False
        self.ontop = self.config.getboolean("StartPosition","ontop")
        self.cover = None

        self.track = common.Track()
        self.draw_window()
        self.init_lyrics()
        self.init_covers()
        self.init_player()
        self.init_dock()
        #self.change_song()
        self.check_song()
        self.win.set_keep_above(self.ontop)
        self.create_menu()
        self.show_status_icon()
        #self.win.queue_draw()
        c.debug('Init done')
        if 'time' in self.player.capabilities and len(self.timers) > 0:
            if not self.timer_id:
                self.timer_id = gobject.timeout_add(500, self.update_time)
                self.update_time()
        elif self.timer_id:
            gobject.source_remove(self.timer_id)
            self.timer_id = None

    # ============================== INIT DBUS ============================== #
    def init_dbus(self):
        c.debug("Initializing dbus")
        DBUS_NAME = "org.freedesktop.DBus"
        DBUS_OBJECT = "/org/freedesktop/DBus"

        #SET Global dbus main loop
        dbus.set_default_main_loop(DBusGMainLoop(set_as_default=True))
        session_bus = dbus.SessionBus()
        dbus_object = session_bus.get_object(DBUS_NAME, DBUS_OBJECT)
        self.dbus_iface = dbus.Interface(dbus_object, DBUS_NAME)

    # ============================== INIT PLAYER ============================ #
    def init_player(self):
        p_name = self.config.get("Player","name")
        if self.player == None or p_name != self.player.get_player_name():
            if self.player != None:
                c.debug("Removing old player")
                self.player.close()
            c.debug("Loading player")
            c_name = '%sPlayer' % (p_name,)
            self.player = __import__(p_name).__dict__[c_name]()
            c.debug("Player loaded: " + p_name)
            #self.emit('player-changed', self.player)
        #self.player.last_song = None
            #if self.player.is_active():
            #    self.player.connect()
        self.player.set_config(self.config)
        self.win.set_player(self.player)

    # ============================== INIT DOCK ============================= #
    def init_dock(self):
        if self.config.getboolean("Docky","value"):
            if not self.dock:
                self.dock = docky.get_item(self)
        else:
            if self.dock:
                self.dock.disconnect()
                self.dock = None

    # ============================== INIT LYRICS ============================ #
    def init_lyrics(self):
        if not self.lyrics:
            self.lyrics = LyricSearch(self.config)
        else:
            self.lyrics.set_config(self.config)

    def init_covers(self):
        if not self.covers:
            self.covers = CoverSearch(self.config)
            self.covers.set_updater(self.update_cover)
        else:
            self.covers.set_config(self.config)

    # ============================== DRAW WINDOW =========================== #
    def draw_window(self):
        theme = self.config.get("Theme","path")
        if not self.win:
            self.win = ui.CoverGloobusUI(self.config)
            self.win.load_theme(theme)
            self.win.add_events (gtk.gdk.KEY_PRESS_MASK)
            self.win.add_events (gtk.gdk.BUTTON_PRESS_MASK)
            self.win.connect('button-press-event', self.clicked)
            self.win.connect('key-press-event', self.keypressed)
            self.win.scale(self.config.getint('Window', 'resize'))
        else:
            self.win.load_theme(theme)
            self.win.scale(self.config.getint('Window', 'resize'))

    # ========================= SHOW STATUS ICON ============================ #
    # Show icon in notification area
    def show_status_icon(self):
        show = self.config.getboolean("StatusIcon","value")
        c.debug('Showing status icon: ' + str(show))
        if self.statusIcon == None and show:
            self.statusIcon = gtk.status_icon_new_from_file(common.ICON_PATH)
            self.statusIcon.set_tooltip("CoverGloobus")
            self.statusIcon.connect('popup-menu', self.status_icon_menu)
        elif self.statusIcon != None:
            self.statusIcon.set_visible(show)

    # ============================ UPDATE CONFIG ============================ #
    # It saves the configuration of the positions
    def update_config(self):
        save_pos = self.win.get_position()
        self.config.set('StartPosition', 'x', str(save_pos[0]))
        self.config.set('StartPosition', 'y', str(save_pos[1]))
        self.config.set('StartPosition', 'ontop', str(int(self.ontop)))

    # ========================= CLICKED ===================================== #
    ##
    ## @param widget Main Application window
    ## @param event Clicked Event
    ## @return None
    ##
    ## This function mask the buttons from mouse
    def clicked(self, widget, event):
        c.debug("Button Pressed: " + str(event.button))
        if event.button == 1 and event.type == gtk.gdk._2BUTTON_PRESS:
            if self.track.cover:
                CoverWindow(self.track)
        elif event.button == 2:
            self.lyrics.load_lyrics(self.track)
        elif event.button == 3:
            c.debug("Right Button Pressed, Launch menu")
            self.menu.popup(None,None,None,3,event.get_time(),0)

        if not self.ontop:
            self.win.set_keep_below(True)

    def status_icon_menu(self, icon, button, time):
        c.debug("Status icon right-clicked")
        if button == 3:
            self.menu.popup(None,None,gtk.status_icon_position_menu,3,time,
                self.statusIcon)

    def keypressed(self, widget, event):
            if event.keyval == 65307:
                self.menu_option_quit(None,None)

    # ============================== MENU =================================== #
    ## @return None
    ##
    ## This function creates and shows the menu
    def create_menu(self):
        if self.menu:
            self.menu.destroy()
        self.menu   = gtk.Menu();
        lyrics  = gtk.MenuItem(_("Show Lyrics"))
        self.menu.append (lyrics);
        tabs    = gtk.MenuItem(_("Show Tabs"))
        self.menu.append (tabs);
        config  = gtk.MenuItem(_("Configure"))
        self.menu.append (config);
        stick   = gtk.CheckMenuItem(_("Stick to desktop"))
        self.menu.append (stick);
        ontop   = gtk.CheckMenuItem(_("Always on top"))
        self.menu.append (ontop);
        blog    = gtk.MenuItem(_("Blog"))
        self.menu.append (blog);
        donate  = gtk.MenuItem(_("Donate"))
        self.menu.append (donate);
        bug     = gtk.MenuItem(_("Report a Bug"))
        self.menu.append (bug);
        about   = gtk.MenuItem(_("About"))
        self.menu.append (about);
        quit    = gtk.MenuItem(_("Quit"))
        self.menu.append (quit)

        stick.set_active(self.config.getboolean("DesktopStick","value"))
        ontop.set_active(self.config.getboolean("StartPosition","ontop"))

        lyrics.connect  ('button-press-event', self.menu_option_lyrics);
        tabs.connect    ('button-press-event', self.menu_option_tabs);
        config.connect  ('button-press-event', self.menu_option_config);
        stick.connect   ("activate"          , self.menu_option_stick)
        ontop.connect   ("activate"          , self.menu_option_ontop)
        blog.connect    ('button-press-event', self.menu_option_blog);
        donate.connect  ('button-press-event', self.menu_option_donate);
        bug.connect     ('button-press-event', self.menu_option_bug);
        about.connect   ('button-press-event', self.menu_option_about);
        quit.connect    ('button-press-event', self.menu_option_quit);

        self.menu.show_all()

    # =========================== MENU OPTION================================ #
    def menu_option_lyrics(self,widget,event):
        c.debug("MENU OPTION: show lyrics")
        self.lyrics.load_lyrics(self.track)

    def menu_option_tabs(self,widget,event):
        c.debug("MENU OPTION: show tabs")
        self.lyrics.load_tabs(self.track)

    def menu_option_config(self,widget,event):
        c.debug("MENU OPTION: configure")
        if not self.conf_window:
            from widgets.configuration import CoverGloobusConfig
            self.update_config()
            self.conf_window = CoverGloobusConfig(self)
            self.conf_window.connect('destroy', self.clear_conf_window)
        else:
            c.warning(_('Configuration already running'))

    def clear_conf_window(self, widget):
        self.conf_window = None

    def menu_option_stick(self,widget):
        c.debug("MENU OPTION: stick to desktop")
        if widget.active:
            self.config.set('DesktopStick', 'value', '1')
        else:
            self.config.set('DesktopStick', 'value', '0')

    def menu_option_ontop(self,widget):
        c.debug("MENU OPTION: always on top")
        self.ontop = bool(widget.active)
        self.config.set('StartPosition', 'ontop', str(int(self.ontop)))
        self.win.set_keep_above(self.ontop)
        if not self.ontop:
            self.win.set_keep_below(True)

    def menu_option_blog(self,widget,event):
        c.debug("MENU OPTION: blog")
        os.system("gnome-open http://gloobus.wordpress.com/")

    def menu_option_donate(self,widget,event):
        c.debug("MENU OPTION: donate")
        os.system("gnome-open \"https://www.paypal.com/cgi-bin/webscr?cmd=_donations&business=guitarboy000%40gmail%2ecom&item_name=Gloobus%2c%20A%20Quicklook%20for%20linux&no_shipping=0&no_note=1&tax=0&currency_code=EUR&lc=US&bn=PP%2dDonationsBF&chars\"");

    def menu_option_bug(self,widget,event):
        c.debug("MENU OPTION: report bug")
        os.system("gnome-open https://bugs.launchpad.net/covergloobus")

    def menu_option_about(self,widget,event):
        c.debug("MENU OPTION: about")
        a = AboutGloobus()
        a.run()
        a.destroy()

    def menu_option_quit(self,widget,event):
        c.debug("MENU OPTION: quit")
        if self.dock:
            self.dock.disconnect()
        self.update_config()
        common.config_save(self.config)
        os.remove('/tmp/covergloobus.pid')
        gtk.main_quit()

    def check_song(self):
        """
            Checks if player is active or not
            if active load current song, controlls if it is different...
        """
        state = self.player.get_state()
        if state == 'playing' or state == 'paused':
            track = self.player.get_track()
        else:
            track = common.Track()
        self.emit('track-changed', track)
        self.emit('state-changed', state)

    def reset_song(self):
        self.emit('track-changed', common.Track())
        self.emit('state-changed', 'paused')
        return False

    def update_cover(self, artist, album, cover):
        if self.track.artist == artist and self.track.album == album:
            c.debug("Updating cover")
            if self.cover != cover:
                self.emit('cover-changed', cover)
                self.cover = cover

    def do_state_changed(self, state):
        self.player_state = state
        c.debug('STATE: ' + state)
        if state == 'started':
            self.player.active = self.player.player_connect()
        elif state == 'closed':
            if self.player.active:
                self.reset_song()
                if self.dock:
                    self.dock.reset()
        elif state == 'playing':
            if self.track.title == '':
                self.check_song()
        elif state == 'stopped':
            self.reset_song()

    def do_track_changed(self, track):
        if not track.cover:
            track.cover = self.covers.search(track)
        if track.cover:
            if self.cover != track.cover:
                self.emit('cover-changed', track.cover)
                self.cover = track.cover
        self.track = track

    def update_time(self):
        time = self.player.get_position()
        if self.time != time:
            #print 'time: %d' %(time,)
            self.time = time
            self.emit('time-changed', time)
        return True

    def connect(self, signal, handler, *args):
        handler_id = super(CoverGloobus, self).connect(signal, handler, *args)
        if signal == 'time-changed':
            self.timers.append(handler_id)
        return handler_id

    def disconnect(self, handler_id):
        if handler_id in self.timers:
            self.timers.remove(handler_id)
        super(CoverGloobus, self).disconnect(handler_id)

gobject.type_register(CoverGloobus)

if __name__ == '__main__':
    pid = common.get_pid()
    if pid:
        c.warning('CoverGloobus already running.')
        sys.exit(1)
    common.cg = CoverGloobus()
    sys.exit(common.cg.main())
