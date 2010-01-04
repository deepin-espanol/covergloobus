import os, sys, gettext, ConfigParser, glob
from cStringIO import StringIO
import config
from colors import *

def config_load():
    conf = ConfigParser.SafeConfigParser()
    conf.readfp(open(config.sysconfdir + '/CoverGloobus.cfg'))
    if os.path.isfile(CONFIG_PATH):
        conf.read(CONFIG_PATH)
    #else:
    #    conf = config_default(conf)
        
    c.debug("Position to start: " 	+ conf.get('StartPosition','x') + "," 
        + conf.get ("StartPosition",'y'))
    c.debug("Theme Name:" 			+ conf.get("Theme","name"))
    c.debug("Player Name:" 			+ conf.get("Player","name"))
    c.debug("Lyrics Name:" 			+ conf.get("Lyrics","name"))
    c.debug("Tabs Name:" 			+ conf.get("Tabs","name"))
    c.debug("On top?:" 				+ conf.get("StartPosition","ontop"))
    c.debug("Amazon Covers:" 		+ conf.get("AmazonCovers","value"))
    c.debug("Docky:" 				+ conf.get("Docky","value"))
    c.debug("Stick to desktop:"		+ conf.get("DesktopStick","value"))
    c.debug("Show status icon:"		+ conf.get("StatusIcon","value"))
    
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

def config_default(conf=None):
    if not conf:
        conf = ConfigParser.SafeConfigParser()
    c.warning(_("Using default Configuration"))
    conf.read(config.sysconfdir + '/CoverGloobus.cfg')
    """
    conf.add_section('StartPosition')
    conf.add_section('Theme')
    conf.add_section('Player')
    conf.add_section('Lyrics')
    conf.add_section('Tabs')
    conf.add_section('AmazonCovers')
    conf.add_section('Docky')
    conf.add_section('DesktopStick')
    conf.add_section('StatusIcon')
    conf.set('StartPosition', 'x', 		"20")
    conf.set('StartPosition', 'y', 		"20")
    conf.set('StartPosition', 'ontop',	"0")
    conf.set('Theme',		'name',  	'BadChoice')
    conf.set('Theme',       'path',     ABS_PATH + '/themes/BadChoice')
    conf.set('Player', 		'name',		'Rhythmbox')		
    conf.set('Lyrics', 		'name', 	'lyricswikia')
    conf.set('Tabs', 		'name', 	'ultimateguitar')
    conf.set('AmazonCovers','value', 	'1')
    conf.set('Docky', 		'value', 	'0')
    conf.set('DesktopStick','value',	'1')
    conf.set('StatusIcon'  ,'value',	'1')
    """
    config_save(conf)
    
    return conf
    
class Theme:
	def __init__(self, name, path):
		self.name = name
		self.path = path
		
	def __str__(self):
		return self.name
		
	def __cmp__(self, other):
		return cmp(self.name, other.name)
		
def get_themes():
	themes = []
	for path in (ABS_PATH+'/themes/' , HOME_PATH+'/.CoverGloobus/themes/'):
		if os.path.exists(path)	:
			for infile in glob.glob( os.path.join(path, '*') ):
				if os.path.exists(infile + "/skin.xml"):
					themes.append(Theme(infile[len(path):], infile))
	return sorted(themes)
    
# ============================================================== #
ABS_PATH = os.path.abspath(os.path.dirname(sys.argv[0]))
HOME_PATH = os.path.expanduser("~")
CONFIG_PATH = HOME_PATH + '/.config/CoverGloobus/CoverGloobus.cfg'
gettext.bindtextdomain('covergloobus', config.prefix+'/share/locale/')
gettext.textdomain('covergloobus')
_ = gettext.gettext
c = colors()
c.set_debug(False)
for a in sys.argv:
	if a == '--debug':
		c.set_debug(True)
		
# ================= DEFAULT CONFIG ======================== #
default_config = StringIO("""\
[AmazonCovers]
value = 1

[DesktopStick]
value = 1

[Docky]
value = 0

[Lyrics]
name = lyricswikia

[Player]
name = Rhythmbox

[StatusIcon]
value = 0

[StartPosition]
y = 400
x = 20
ontop = 0

[Tabs]
name = ultimateguitar

[Theme]
name = BadChoice
path = """ + ABS_PATH + """/themes/BadChoice
""")
