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

import fcntl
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
from common import ObserversList
from common import State
from common import Track
from coversearch import CoverSearch
from lyricsearch import LyricSearch
from widgets.about import AboutGloobus
from widgets.configuration import Configuration
from widgets.window import CoverWindow

if gtk.pygtk_version < (2,10,0):
    c.error("PyGtk 2.10.0 or later required")
    raise SystemExit

class CoverGloobus(object):
    config       = None
    dbus_iface   = None
    dock         = None
    lyrics       = None
    covers       = None
    menu         = None
    player       = None
    track        = Track()
    win          = None

    time = 0
    _timer_id = None
    _cover = None
    _status_icon = None

    def __init__(self):
        super(CoverGloobus, self).__init__()
        self._observers = (ObserversList(),
                           ObserversList(),
                           ObserversList(),
                           ObserversList())
        self.attach(common.TRACK, self.update_track)
        self.attach(common.STATE, self.update_state)

    def main(self):
        try:
            self._lock = open(common.LOCK_PATH, 'w')
            fcntl.lockf(self._lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except:
            c.warning(_('CoverGloobus is already running'),True)
            return -1
        self.init_dbus()

        self.config = common.config_load()

        gobject.idle_add(self.init)

        return gtk.main()

    def init(self):
        self.k_ctrl = False
        self.ontop = self.config.getboolean("Window","ontop")
        self.cover = None

        self.init_lyrics()
        self.init_covers()
        self.init_player()
        self.init_ui()
        self.init_dock()
        self.init_menu()

        self.check_song()

        self.show_status_icon()

        if 'time' in self.player.capabilities and len(self._observers[common.TIME]) > 0:
            if not self._timer_id:
                self._timer_id = gobject.timeout_add(500, self.update_time)
                self.update_time()
        elif self._timer_id:
            gobject.source_remove(self._timer_id)
            self._timer_id = None

        c.debug('Init done')
        return False

    def init_dbus(self):
        c.debug("Initializing dbus")
        DBUS_NAME = "org.freedesktop.DBus"
        DBUS_OBJECT = "/org/freedesktop/DBus"

        #SET Global dbus main loop
        dbus.set_default_main_loop(DBusGMainLoop(set_as_default=True))
        session_bus = dbus.SessionBus()
        dbus_object = session_bus.get_object(DBUS_NAME, DBUS_OBJECT)
        self.dbus_iface = dbus.Interface(dbus_object, DBUS_NAME)

    def init_player(self):
        p_name = self.config.get("Player","name")
        if self.player == None or p_name != self.player.get_player_name():
            self.reset_track()
            if self.player != None:
                c.debug("Removing old player")
                self.player.close()
            c.debug("Loading player")
            c_name = '%sPlayer' % (p_name,)
            self.player = __import__(p_name).__dict__[c_name](self)
            c.debug("Player loaded: " + p_name)

    def init_dock(self):
        if self.config.getboolean("Docky","value"):
            if not self.dock:
                self.dock = docky.get_item(self)
        else:
            if self.dock:
                self.dock.disconnect()
                self.dock = None

    def init_lyrics(self):
        if not self.lyrics:
            self.lyrics = LyricSearch(self)
        self.lyrics.init()

    def init_covers(self):
        if not self.covers:
            self.covers = CoverSearch(self)
        self.covers.init()

    def init_ui(self):
        if not self.win:
            self.win = ui.CoverGloobusUI(self)
            self.win.connect('button-press-event', self.clicked)
            self.win.connect('key-press-event', self.keypressed)
            self.win.set_keep_above(self.ontop)
        self.win.init()

    def show_status_icon(self):
        show = self.config.getboolean("StatusIcon","value")
        c.debug('Showing status icon: ' + str(show))
        if self._status_icon == None and show:
            self._status_icon = gtk.status_icon_new_from_file(common.ICON_PATH)
            self._status_icon.set_tooltip("CoverGloobus")
            self._status_icon.connect('popup-menu', self.status_icon_menu)
        elif self._status_icon != None:
            self._status_icon.set_visible(show)

    def update_config(self):
        x,y = self.win.get_position()
        self.config.set('Window', 'x', str(x))
        self.config.set('Window', 'y', str(y))
        self.config.set('Window', 'ontop', '1' if self.ontop else '0')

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
                self._status_icon)

    def keypressed(self, widget, event):
        if event.keyval == 65307:
            self.quit()

    def init_menu(self):
        if self.menu:
            self.menu.destroy()
        self.menu   = gtk.Menu()
        lyrics  = gtk.MenuItem(_("Show Lyrics"))
        self.menu.append (lyrics)
        tabs    = gtk.MenuItem(_("Show Tabs"))
        self.menu.append (tabs)
        config  = gtk.MenuItem(_("Configure"))
        self.menu.append (config)
        stick   = gtk.CheckMenuItem(_("Stick to desktop"))
        self.menu.append (stick)
        ontop   = gtk.CheckMenuItem(_("Always on top"))
        self.menu.append (ontop)
        blog    = gtk.MenuItem(_("Blog"))
        self.menu.append (blog)
        donate  = gtk.MenuItem(_("Donate"))
        self.menu.append (donate)
        bug     = gtk.MenuItem(_("Report a Bug"))
        self.menu.append (bug)
        about   = gtk.MenuItem(_("About"))
        self.menu.append (about)
        quit    = gtk.MenuItem(_("Quit"))
        self.menu.append (quit)

        stick.set_active(self.config.getboolean("Window","stick"))
        ontop.set_active(self.config.getboolean("Window","ontop"))

        lyrics.connect('button-press-event', lambda w, e: self.lyrics.load('lyrics', self.track))
        tabs.connect  ('button-press-event', lambda w, e: self.lyrics.load('tabs', self.track))
        #config.connect('button-press-event', self.menu_option_config)
        config.connect('button-press-event', lambda w, e: Configuration.run(self))
        stick.connect ("activate"          , lambda w: self.win.set_stick(w.active))
        ontop.connect ("activate"          , self.menu_option_ontop)
        blog.connect  ('button-press-event', lambda w, e: os.system("gnome-open http://gloobus.wordpress.com/"))
        donate.connect('button-press-event', lambda w, e: os.system("gnome-open \"https://www.paypal.com/cgi-bin/webscr?cmd=_donations&business=guitarboy000%40gmail%2ecom&item_name=Gloobus%2c%20A%20Quicklook%20for%20linux&no_shipping=0&no_note=1&tax=0&currency_code=EUR&lc=US&bn=PP%2dDonationsBF&chars\""))
        bug.connect   ('button-press-event', lambda w, e: os.system("gnome-open https://bugs.launchpad.net/covergloobus"))
        about.connect ('button-press-event', lambda w, e: AboutGloobus.run())
        quit.connect  ('button-press-event', lambda w, e: self.quit())

        self.menu.show_all()

    def menu_option_ontop(self,widget):
        c.debug("MENU OPTION: always on top")
        self.ontop = bool(widget.active)
        self.config.set('Window', 'ontop', '1' if self.ontop else '0')
        self.win.set_keep_above(self.ontop)
        if not self.ontop:
            self.win.set_keep_below(True)

    def quit(self):
        c.debug("MENU OPTION: quit")
        if self.dock:
            self.dock.disconnect()
        self.update_config()
        common.config_save(self.config)
        gtk.main_quit()

    def check_song(self):
        """Checks if player is active or not
           if active load current song, controlls if it is different...
        """
        state = self.player.get_state()
        if state in (State.PLAYING, State.PAUSED):
            track = self.player.get_track()
        else:
            track = Track()
        self.update(common.TRACK, track)
        self.update(common.STATE, state)

    def reset_track(self):
        self.update(common.TRACK, Track())
        self.update(common.STATE, State.PAUSED)
        return False

    def update_cover(self, artist, album, cover):
        if self.track.artist == artist and self.track.album == album:
            c.debug("Updating cover")
            if self.cover != cover:
                self.update(common.COVER, cover)
                self.cover = cover

    def update_state(self, state):
        self.player_state = state
        if state == State.STARTED:
            self.player.active = self.player.connect()
            if 'time' in self.player.capabilities and not self._timer_id:
                if len(self._observers[common.TIME]) > 0:
                    self._timer_id = gobject.timeout_add(500, self.update_time)
                    self.update_time()
        elif state == State.CLOSED:
            if self.player.active:
                self.reset_track()
                if self.dock:
                    self.dock.reset()
            if self._timer_id:
                gobject.source_remove(self._timer_id)
                self._timer_id = None
        elif state == State.PLAYING:
            if self.track.title == '':
                self.check_song()
        elif state == State.STOPPED:
            self.reset_track()

    def update_track(self, track):
        if not track.cover:
            track.cover = self.covers.search(track)
        if track.cover:
            if self.cover != track.cover:
                self.update(common.COVER, track.cover)
                self.cover = track.cover
        else:
            self.update(common.COVER, None)
            self.cover = None
        self.track = track

    def update_time(self):
        time = self.player.get_position()
        if self.time != time:
            #print 'time: %d' %(time,)
            self.time = time
            self.update(common.TIME, time)
        return True

    def attach(self, target, callback, *args):
        return self._observers[target].attach(callback, *args)

    def update(self, target, *args):
        for callback in self._observers[target]:
            callback(*args)

if __name__ == '__main__':
    common.cg = CoverGloobus()
    sys.exit(common.cg.main())
