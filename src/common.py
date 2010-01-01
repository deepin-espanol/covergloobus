import os, sys, gettext, ConfigParser
import config
from colors import *

CONFIG_PATH = os.path.expanduser("~") + '/.config/CoverGloobus/CoverGloobus.cfg'

def config_load():
    conf = ConfigParser.SafeConfigParser()
    if os.path.isfile(CONFIG_PATH):
        conf.read(CONFIG_PATH)
    else:
        conf = config_deafult(conf)
        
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

def config_default(conf):
    c.warning(_("Using default Configuration"))
    
    conf.add_section('StartPosition')
    conf.add_section('Theme')
    conf.add_section('Player')
    conf.add_section('Lyrics')
    conf.add_section('Tabs')
    conf.add_section('AmazonCovers')
    conf.add_section('Docky')
    conf.add_section('DesktopStick')
    conf.set('StartPosition', 'x', 		"20")
    conf.set('StartPosition', 'y', 		"20")
    conf.set('StartPosition', 'ontop',	"0")
    conf.set('Theme',		'name',  	'BadChoice')
    conf.set('Player', 		'name',		'Rhythmbox')		
    conf.set('Lyrics', 		'name', 	'lyricswikia')
    conf.set('Tabs', 		'name', 	'ultimateguitar')
    conf.set('AmazonCovers','value', 	'1')
    conf.set('Docky', 		'value', 	'0')
    conf.set('DesktopStick','value',	'1')
    
    config_save(conf)
    
    return conf
    
# ============================================================== #
gettext.bindtextdomain('covergloobus', config.prefix+'/share/locale/')
gettext.textdomain('covergloobus')
_ = gettext.gettext
c = colors()
try:
    sys.argv[1] == '--debug'
    c.set_debug(True)	
except:
    c.set_debug(False)
