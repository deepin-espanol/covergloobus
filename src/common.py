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

import cairo
import ConfigParser
import gettext
import os
import sys
import re
import weakref

import config

from glob import glob

class Notifier:
    debug = False
    colors = {
        "reset"     : "\x1b[0m",
        "bold"      : "\x1b[01m",
        "teal"      : "\x1b[36;06m",
        "turquoise" : "\x1b[36;01m",
        "fucsia"    : "\x1b[35;01m",
        "purple"    : "\x1b[35;06m",
        "blue"      : "\x1b[34;01m",
        "darkblue"  : "\x1b[34;06m",
        "green"     : "\x1b[32;01m",
        "darkgreen" : "\x1b[32;06m",
        "yellow"    : "\x1b[33;01m",
        "brown"     : "\x1b[33;06m",
        "red"       : "\x1b[31;01m",
        "darkred"   : "\x1b[31;06m"
    }

    def set_debug(self, debug):
        self.debug = debug

    def color(self, color, text):
        return self.colors[color] + text + self.colors['reset']

    def debug(self, message):
        if self.debug:
            print self.color('blue', '[DEBUG] ') + message

    def info(self, message, notify=False):
        print self.color('bold', '[INFO] ') + message
        if notify:
            notify(message)

    def warning(self, message, notify=False):
        print self.color('red', '[WARNING] ') + message
        if notify:
            notify(message)

    def error(self, message):
        print self.color('darkred', '[ERROR] ') + message

    def notify(self, message):
        os.system('notify-send --icon=covergloobus CoverGloobus "' + message + '"')

def config_load():
    conf = config_default()
    if os.path.isfile(CONFIG_PATH):
        conf.read(CONFIG_PATH)
    else:
        c.warning(_("Using default Configuration"))

    c.debug("CONF: Start position: "    + conf.get('StartPosition','x') + ","
        + conf.get ("StartPosition",'y'))
    c.debug("CONF: Theme Name:"         + conf.get("Theme","name"))
    c.debug("CONF: Player Name:"        + conf.get("Player","name"))
    c.debug("CONF: Lyrics Name:"        + conf.get("Lyrics","name"))
    c.debug("CONF: Tabs Name:"          + conf.get("Tabs","name"))
    c.debug("CONF: On top?:"            + conf.get("StartPosition","ontop"))
    c.debug("CONF: Docky:"              + conf.get("Docky","value"))
    c.debug("CONF: Stick to desktop:"   + conf.get("DesktopStick","value"))
    c.debug("CONF: Show status icon:"   + conf.get("StatusIcon","value"))

    return conf

def config_save(conf):
    if not os.path.isfile(CONFIG_PATH):
        d = os.path.dirname(CONFIG_PATH)
        c.debug(_('Configuration dir path') + ": " + d)
        if not os.path.exists(d):
            c.warning(_("Creating configuration directory"))
            os.makedirs(d)

    f = open(CONFIG_PATH, 'wb')
    conf.write(f)
    f.close()
    c.debug('Configuration saved')

def config_default(conf=None):
    if not conf:
        conf = ConfigParser.SafeConfigParser()
    #conf.add_section('StartPosition')
    conf.add_section('Theme')
    conf.add_section('Player')
    conf.add_section('Lyrics')
    conf.add_section('Tabs')
    conf.add_section('Covers')
    conf.add_section('Docky')
    #conf.add_section('DesktopStick')
    conf.add_section('StatusIcon')
    conf.add_section('Background')
    conf.add_section('MPD')
    conf.add_section('Window')

    #conf.set('StartPosition','x'       ,'20')
    #conf.set('StartPosition','y'       ,'20')
    #conf.set('StartPosition','ontop'   ,'0')
    conf.set('Theme'        ,'name'    ,'BadChoice')
    conf.set('Theme'        ,'path'    ,ABS_PATH + '/themes/BadChoice')
    conf.set('Player'       ,'name'    ,'Rhythmbox')
    conf.set('Lyrics'       ,'name'    ,'lyricswikia')
    conf.set('Lyrics'       ,'widget'  ,'0')
    conf.set('Lyrics'       ,'window'  ,'new')
    conf.set('Lyrics'       ,'refresh' ,'0')
    conf.set('Lyrics'       ,'try_all' ,'0')
    conf.set('Lyrics'       ,'cache'   ,'0')
    conf.set('Covers'       ,'search_location' ,'1')
    conf.set('Covers'       ,'search_custom' ,'0')
    conf.set('Covers'       ,'search_pattern' ,'')
    conf.set('Covers'       ,'download','0')
    conf.set('Covers'       ,'search_engine', 'Amazon')
    conf.set('Covers'       ,'try_all' ,'0')
    #conf.set('Lyrics'       ,'cache_time' ,'0')
    conf.set('Tabs'         ,'name'    ,'ultimateguitar')
    #conf.set('Tabs'         ,'try_all' ,'0')
    conf.set('Docky'        ,'value'   ,'0')
    conf.set('Docky'        ,'time','1')
    #conf.set('DesktopStick' ,'value'   ,'1')
    conf.set('StatusIcon'   ,'value'   ,'1')
    conf.set('Background'   ,'show'    ,'0')
    conf.set('Background'   ,'opacity' ,'0.5')
    conf.set('MPD'          ,'host'    ,'localhost')
    conf.set('MPD'          ,'port'    ,'6600')
    conf.set('MPD'          ,'password','')
    conf.set('MPD'          ,'path'    ,HOME_PATH + '/Music')
    conf.set('Window'       ,'resize'  ,'100')
    conf.set('Window'       ,'stick'   ,'0')
    conf.set('Window'       ,'ontop'   ,'0')
    conf.set('Window'       ,'x'       ,'20')
    conf.set('Window'       ,'y'       ,'20')

    return conf

class Theme:
    def __init__(self, name, path):
        self.name = name
        self.path = path

    def __str__(self):
        return self.name

    def __cmp__(self, other):
        return cmp(self.name.lower(), other.name.lower())

def get_themes():
    themes = []
    for path in (ABS_PATH+'/themes/' , THEME_PATH):
        for infile in glob( os.path.join(path, '*') ):
            if os.path.exists(infile + "/skin.xml"):
                themes.append(Theme(infile[len(path):], infile))
    themes.sort()
    return themes

def get_players():
    players = [os.path.basename(f)[:-3]
        for f in glob( os.path.join(ABS_PATH, 'players', '*.py') )]
    players.sort()
    return players

class Track(object):
    def __init__(self, title='', album='',artist='',rating='0',cover='',
        genre='', year='0', tracknumber='0', location='', length=''):
        self.title = title
        self.album = album
        self.artist = artist

        self.cover = cover
        self.genre = genre
        self.location = location

        try:
            self.rating = int(rating)
        except:
            self.rating = 0
        try:
            self.year = int(year)
        except:
            self.year = 0
        try:
            self.tracknumber = int(tracknumber)
        except:
            self.tracknumber = 0
        try:
            self.length = int(length)
        except:
            self.length = 0

    def __str__(self):
        return self.artist + ', ' + self.title + ', ' + self.album + ', ' + str(self.rating) + ', ' + self.cover + ', ' + self.genre

class State:
    PLAYING = 0
    PAUSED = 1
    STOPPED = 2
    STARTED = 3
    CLOSED = 4

    @staticmethod
    def get(string):
        if string == 'playing':
            return State.PLAYING
        elif string == 'paused':
            return State.PAUSED
        elif string == 'stopped':
            return State.STOPPED
        elif string == 'started':
            return State.STARTED
        elif string == 'closed':
            return State.CLOSED
        else:
            raise Exception()

class GenericLyric(object):
    _loaded = False
    @staticmethod
    def load():
        if not GenericLyric._loaded:
            sys.path.insert(0, os.path.join(ABS_PATH, 'lyrics'))
            for infile in glob(os.path.join(ABS_PATH, 'lyrics', '*.py')):
                __import__(os.path.basename(infile)[:-3])
                GenericLyric.loaded = True
        return GenericLyric.__subclasses__()

class GenericTab(object):
    _loaded = False
    @staticmethod
    def load():
        if not GenericLyric._loaded:
            sys.path.insert(0, os.path.join(ABS_PATH, 'tabs'))
            for infile in glob(os.path.join(ABS_PATH, 'tabs', '*.py')):
                __import__(os.path.basename(infile)[:-3])
        return GenericTab.__subclasses__()

class GenericCover(object):
    _loaded = False
    @staticmethod
    def load():
        if not GenericCover._loaded:
            sys.path.insert(0, os.path.join(ABS_PATH, 'covers'))
            for infile in glob(os.path.join(ABS_PATH, 'covers', '*.py')):
                __import__(os.path.basename(infile)[:-3])
        return GenericCover.__subclasses__()

class Observer(object):
    def __init__(self, target, callback, *args):
        super(Observer, self).__init__()
        self.target = target
        self.callback = callback
        self.args = args

    def __call__(self, *args):
        if not self.callback is None:
            args += self.args
            self.callback(*args)

def draw_background(context, width, height, opacity=0.8, r=12):
    """
        This function draws a nice semiblack background using cairo.

        @param context: Cairo context
        @param width: width of the rectangle to draw
        @param height: height of the rectangle to draw
        @param opacity: background opacity
        @param r: background roundness
        @return: None
    """
    context.set_operator(cairo.OPERATOR_OVER);
    context.set_source_rgba (0, 0, 0, opacity)

    context.move_to (r, 0)
    context.line_to (width - r, 0)
    context.curve_to(width - r, 0, width, 0, width, r )
    context.line_to (width, height - r )
    context.curve_to(width, height - r, width , height, width - r, height)
    context.line_to (r, height)
    context.curve_to(r, height, 0, height, 0, height - r)
    context.line_to (0, r)
    context.curve_to(0, r, 0, 0, r, 0)
    context.fill    ()

# ============================= HTML_UNESCAPE ================================ #

def html_unescape(text):
    """
        Removes HTML or XML character references and entities from a text string.
        from Fredrik Lundh
        http://effbot.org/zone/re-sub.htm#unescape-html

        @param text The HTML (or XML) source text.
        @return The plain text, as a Unicode string, if necessary.
    """
    def fixup(m):
        text = m.group(0)
        if text[:2] == "&#":
            # character reference
            try:
                if text[:3] == "&#x":
                    return unichr(int(text[3:-1], 16))
                else:
                    return unichr(int(text[2:-1]))
            except ValueError:
                pass
        else:
            # named entity
            try:
                text = unichr(htmlentitydefs.name2codepoint[text[1:-1]])
            except KeyError:
                pass
        return text # leave as is
    return re.sub("&#?\w+;", fixup, text)

# ============================================================================ #

GLOOBUS_URL = 'http://gloobus.net/'

ABS_PATH = os.path.abspath(os.path.dirname(sys.argv[0]))
ICON_PATH = ABS_PATH + '/images/covergloobus.png'
HOME_PATH = os.path.expanduser("~")

if not os.path.exists(HOME_PATH + '/.CoverGloobus/'):
    os.mkdir(HOME_PATH+'/.CoverGloobus/')

LOCK_PATH = HOME_PATH + '/.CoverGloobus/CoverGloobus.lock'
CONFIG_PATH = HOME_PATH + '/.config/CoverGloobus/CoverGloobus.cfg'

CACHE_PATH = HOME_PATH + '/.cache/CoverGloobus/'
if not os.path.exists(CACHE_PATH):
    os.mkdir(CACHE_PATH)

THEME_PATH = HOME_PATH+'/.CoverGloobus/themes/'
if not os.path.exists(THEME_PATH):
    os.mkdir(THEME_PATH)

THREAD_COUNTER = 0

COVER, STATE, TIME, TRACK = range(4)

sys.path.insert(0,ABS_PATH + "/players")
sys.path.insert(0,ABS_PATH + "/widgets")

gettext.bindtextdomain('covergloobus', config.prefix+'/share/locale/')
gettext.textdomain('covergloobus')
_ = gettext.gettext

c = Notifier()

for a in sys.argv:
    if a == '--debug':
        c.set_debug(True)
        c.debug('Installed themes:')
        for theme in get_themes():
            print theme, ',',
        print '\n'
        c.debug('Installed players:')
        print get_players()

c.debug("Prefix: " + config.prefix)
#c.debug(config.prefix+'/share/locale/')
#c.debug(config.sysconfdir)
c.debug("ABS_PATH: " + ABS_PATH)

cg = None
