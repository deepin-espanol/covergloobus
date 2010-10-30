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

#import cairo
import gettext
import htmlentitydefs
import os
import string
import sys
import re
#import weakref

from ConfigParser import SafeConfigParser
from urllib2 import urlopen

from config import prefix as PREFIX

from glob import glob

class Notifier:
    _debug = False
#    colors = {
#        "reset"     : "\x1b[0m",
#        "bold"      : "\x1b[01m",
#        "teal"      : "\x1b[36;06m",
#        "turquoise" : "\x1b[36;01m",
#        "fucsia"    : "\x1b[35;01m",
#        "purple"    : "\x1b[35;06m",
#        "blue"      : "\x1b[34;01m",
#        "darkblue"  : "\x1b[34;06m",
#        "green"     : "\x1b[32;01m",
#        "darkgreen" : "\x1b[32;06m",
#        "yellow"    : "\x1b[33;01m",
#        "brown"     : "\x1b[33;06m",
#        "red"       : "\x1b[31;01m",
#        "darkred"   : "\x1b[31;06m"
#    }

    def set_debug(self, debug):
        self._debug = debug

    def debug(self, message): #blue
        if self._debug:
            print '\x1b[34;01m[DEBUG]\x1b[0m' + message

    def info(self, message, notify=False): #bold
        print '\x1b[01m[INFO]\x1b[0m' + message
        if notify:
            self.notify(message)

    def warning(self, message, notify=False): #red
        print '\x1b[31;01m[WARNING]\x1b[0m' + message
        if notify:
            self.notify(message)

    def error(self, message, notify=False): #darkred
        print '\x1b[31;06m[ERROR]\x1b[0m' + message
        if notify:
            self.notify(message)

    def notify(self, message):
        os.system('notify-send --icon=covergloobus CoverGloobus "' + message + '"')

class Config(SafeConfigParser):
    def __init__(self, default=False):
        SafeConfigParser.__init__(self)
        self.add_section('General')
        self.set('General', 'start_at_login', '0')
        self.set('General', 'hide_if_inactive', '0')
        self.set('General', 'show_status_icon', '1')
        self.set('General', 'player', 'Rhythmbox')

        self.add_section('Lyrics')
        self.set('Lyrics', 'lyrics_source', 'lyricswikia')
        self.set('Lyrics', 'tabs_source', 'ultimateguitar')
        self.set('Lyrics', 'widget', '0')
        self.set('Lyrics', 'window', 'new')
        self.set('Lyrics', 'refresh', '0')
        self.set('Lyrics', 'try_all', '0')
        self.set('Lyrics', 'cache', '0')
        self.set('Lyrics', 'lyricsfly_key', '1c0736f65ac693cbd-temporary.API.access')

        self.add_section('Covers')
        self.set('Covers', 'search_location', '1')
        self.set('Covers', 'search_custom', '0')
        self.set('Covers', 'search_pattern', '')
        self.set('Covers', 'download', '0')
        self.set('Covers', 'search_engine', 'Amazon')
        self.set('Covers', 'try_all', '0')


        self.add_section('Docky')
        self.set('Docky', 'show', '0')
        self.set('Docky', 'time', '1')

        self.add_section('MPD')
        self.set('MPD', 'host', 'localhost')
        self.set('MPD', 'port', '6600')
        self.set('MPD', 'password', '')
        self.set('MPD', 'path', HOME_PATH + '/Music')

        self.add_section('Window')
        self.set('Window', 'theme', ABS_PATH + '/themes/BadChoice')
        self.set('Window', 'resize', '100')
        self.set('Window', 'stick', '0')
        self.set('Window', 'ontop', '0')
        self.set('Window', 'x', '20')
        self.set('Window', 'y', '20')
        self.set('Window', 'hide_inactive', '0')
        self.set('Window', 'show_background', '0')
        self.set('Window', 'background_opacity', '0.5')
        self.set('Window', 'background_color', '#000')
        self.set('Window', 'long_text', 'theme')

        if not default and os.path.isfile(CONFIG_PATH):
            self.read(CONFIG_PATH)
        else:
            c.warning(_("Using default Configuration"))

    def save(self):
        if not os.path.isfile(CONFIG_PATH):
            path = os.path.dirname(CONFIG_PATH)
            if not os.path.exists(path):
                c.warning(_("Creating configuration directory"))
                os.makedirs(path)

        with open(CONFIG_PATH, 'wb') as f:
            self.write(f)
            c.debug('Configuration saved')

#def config_load():
#    conf = config_default()
#    if os.path.isfile(CONFIG_PATH):
#        conf.read(CONFIG_PATH)
#    else:
#        c.warning(_("Using default Configuration"))

#    return conf

#def config_save(conf):
#    if not os.path.isfile(CONFIG_PATH):
#        d = os.path.dirname(CONFIG_PATH)
#        c.debug(_('Configuration dir path') + ": " + d)
#        if not os.path.exists(d):
#            c.warning(_("Creating configuration directory"))
#            os.makedirs(d)

#    f = open(CONFIG_PATH, 'wb')
#    conf.write(f)
#    f.close()
#    c.debug('Configuration saved')

#def config_default(conf=None):
#    if not conf:
#        conf = ConfigParser.SafeConfigParser()

#    conf.add_section('General')
#    conf.set('General', 'start_at_login', '0')
#    conf.set('General', 'hide_if_inactive', '0')
#    conf.set('General', 'show_status_icon', '1')
#    conf.set('General', 'player', 'Rhythmbox')

#    conf.add_section('Lyrics')
#    conf.set('Lyrics', 'lyrics_source', 'lyricswikia')
#    conf.set('Lyrics', 'tabs_source', 'ultimateguitar')
#    conf.set('Lyrics', 'widget', '0')
#    conf.set('Lyrics', 'window', 'new')
#    conf.set('Lyrics', 'refresh', '0')
#    conf.set('Lyrics', 'try_all', '0')
#    conf.set('Lyrics', 'cache', '0')
#    conf.set('Lyrics', 'lyricsfly_key', '1c0736f65ac693cbd-temporary.API.access')

#    conf.add_section('Covers')
#    conf.set('Covers', 'search_location', '1')
#    conf.set('Covers', 'search_custom', '0')
#    conf.set('Covers', 'search_pattern', '')
#    conf.set('Covers', 'download', '0')
#    conf.set('Covers', 'search_engine', 'Amazon')
#    conf.set('Covers', 'try_all', '0')


#    conf.add_section('Docky')
#    conf.set('Docky', 'show', '0')
#    conf.set('Docky', 'time', '1')

#    conf.add_section('MPD')
#    conf.set('MPD', 'host', 'localhost')
#    conf.set('MPD', 'port', '6600')
#    conf.set('MPD', 'password', '')
#    conf.set('MPD', 'path', HOME_PATH + '/Music')

#    conf.add_section('Window')
#    conf.set('Window', 'theme', ABS_PATH + '/themes/BadChoice')
#    conf.set('Window', 'resize', '100')
#    conf.set('Window', 'stick', '0')
#    conf.set('Window', 'ontop', '0')
#    conf.set('Window', 'x', '20')
#    conf.set('Window', 'y', '20')
#    conf.set('Window', 'hide_inactive', '0')
#    conf.set('Window', 'show_background', '0')
#    conf.set('Window', 'background_opacity', '0.5')
#    conf.set('Window', 'background_color', '#000')
#    conf.set('Window', 'long_text', 'theme')

#    return conf

def get_themes():
    class Theme:
        def __init__(self, name, path):
            self.name = name
            self.path = path
    themes = []
    for path in (ABS_PATH+'/themes/' , THEME_PATH):
        for folder in os.listdir(path):
            if os.path.exists(os.path.join(path, folder, 'skin.xml')):
                themes.append(Theme(folder, os.path.join(path, folder)))
    themes.sort(key=lambda theme: theme.name.lower())
    return themes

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
    PLAYING = 1
    PAUSED = 2
    STOPPED = 3
    STARTED = 4
    CLOSED = 5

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

#def draw_background(context, width, height, opacity=0.8, r=12):
#    """
#        This function draws a nice semiblack background using cairo.

#        @param context: Cairo context
#        @param width: width of the rectangle to draw
#        @param height: height of the rectangle to draw
#        @param opacity: background opacity
#        @param r: background roundness
#        @return: None
#    """
#    context.set_operator(cairo.OPERATOR_OVER);
#    context.set_source_rgba (0, 0, 0, opacity)

#    context.move_to (r, 0)
#    context.line_to (width - r, 0)
#    context.curve_to(width - r, 0, width, 0, width, r )
#    context.line_to (width, height - r )
#    context.curve_to(width, height - r, width , height, width - r, height)
#    context.line_to (r, height)
#    context.curve_to(r, height, 0, height, 0, height - r)
#    context.line_to (0, r)
#    context.curve_to(0, r, 0, 0, r, 0)
#    context.fill    ()

def check_command(command):
    p = '/proc'
    for f in os.listdir(p):
        path = os.path.join(p, f, 'comm')
        if os.path.exists(path):
            c = open(path).read().strip()
            if c == command:
                return f
    return None

def html_unescape(text):
    """ Removes HTML or XML character references and entities from a text string.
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

def wikilyrics_get_album(artist, title):
    artist = urllib2.quote(artist.replace(" ","_").encode('utf-8'))
    title = urllib2.quote(title.replace(" ","_").encode('utf-8'))

    url = "http://lyrics.wikia.com/" + artist + ":" + title
    c.debug("Getting Album: " + URL)
    try:
        webcode = urlopen(URL).read()
        #        appears on the album         //First string
        #        (.*?)                        //Match the title the first time (the ? adds a nongreedy search)
        #        \(.*/>                        //What is afeter the title (its non-greedy so it will return the first one)
        regexp = re.compile ("appears on the album (.*?)\(.*/>",re.DOTALL)
        m = re.search(regexp, webcode)
        return m.group(1)
    except:
        return ""

def name_hash(s, artist=False):
    """ Prepares song title or artist name for cache file name.

        @param str: string - title or artist
        @param artist: boolean - True if str is artist name
        @return: string - prepared artist or title name
    """
    s = s.decode('utf-8').lower()
    if artist:
        s = re.sub('^the\s*', '', s)
    else:
        s = re.sub('[\[\(]\s*(live|bonus|feat|ft).*?[\]\)]', '', s)
    s = s.encode('utf-8')
    s = s.translate(string.maketrans('',''), string.punctuation + ' -')
    return s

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

gettext.bindtextdomain('covergloobus', PREFIX + '/share/locale/')
gettext.textdomain('covergloobus')
_ = gettext.gettext

c = Notifier()

config = None

for a in sys.argv:
    if a == '--debug':
        c.set_debug(True)
        c.debug('Installed themes:')
        for theme in get_themes():
            print '   * ', theme.name, ','
        c.debug('Installed players:')
        import players
        for player in players.get_players():
            print '   * ', player
    elif a == '--default-config':
        config = Config(True)

if not config:
    config = Config()

c.debug("Prefix: " + PREFIX)
c.debug("ABS_PATH: " + ABS_PATH)
