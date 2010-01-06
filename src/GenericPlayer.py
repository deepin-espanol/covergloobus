#!/usr/bin/env python

import dbus, gtk, os, urllib
from gtk import gdk

# A Generic API to a Music Player. 
# All Players must extend this class

class GenericPlayer:
    """
    This class has the basic functions for the player,
    There are some of them that must be implemented for each SpecificPlayer, Please, take a look at BansheePlayer.py for
    an example
    """
    __name__         = 'GenericPlayer'
    __version__     = '0.0'
    __author__         = 'BadChoice (guitarboy000@gmail.com)'
    __desc__         = 'A Generic API to a Music Player. All Players must extend this'
    
    ## Variable used to hold the dbus session, this variable cand be used by the specific players
    session_bus = False
    ## This variable will be used to store the name of the playing song 
    ## <br><b>It has to be updated in the specificPlayer class </b>
    last_song = ""
    active = False
    connected = False
    
    state_handler = None
    dbus = None
    
    DBUS_NAME = None
    
    def __init__(self, d=None):
        if d:
            self.dbus = d
        if self.DBUS_NAME:
            dbus.SessionBus().add_signal_receiver(self._dbus_handler, 
                "NameOwnerChanged", 'org.freedesktop.DBus', 
                None, '/org/freedesktop/DBus')
                
    def _dbus_handler(self, name, a=None, b=None):
        if name == self.DBUS_NAME and self.state_handler:
            if self.is_active():
                self.state_handler(state='started')
            else:
                self.state_handler(state='closed')
    
    def close(self):
        self.disconnect()
        if self.DBUS_NAME:
            dbus.SessionBus().remove_signal_receiver(self._dbus_handler, 
                "NameOwnerChanged", 'org.freedesktop.DBus', 
                None, '/org/freedesktop/DBus')
    
    def set_handler(self, handler):
        self.state_handler = handler
        
    def search_cover(self, filename=False, data=False,unquote=True):
        if filename:
            if filename[:7] == 'file://':
                filename = filename[7:]
            if unquote:
                filename = urllib.unquote(filename.encode('utf-8'))
            dirname = os.path.dirname(filename)
            for base in ('folder', 'cover', 'front', 'album', 'albumart', 'Folder', 'Cover', 'Front', 'Album'):
                filename = os.path.join(dirname, '{0}.jpg'.format(base))
                if os.path.exists(filename):
                    return filename
            if data:
                filename = os.path.join(dirname, '{0} - {0}.jpg'.format(data['artist'], data['album']))
                if os.path.exists(filename):
                    return filename
        if data:
            pass
        return ''
        
    def get_player_name(self):
        return self.__name__
        
    # =========================== ABSTRACT PART ============================= #
    
    def get_track(self, data=None):
        pass
    
    ## Look if the player is running or not
    ## \return True if active or False if not
    def is_active(self, dbus_iface=None):        #Is the player open?
        pass

    ## Connect with the player DBUS 
    def connect(self):                            #Connect with dbus
        pass
        
    def disconnect(self):
        pass
    
    ## \return Name of the song string
    def get_title(self):                            #Get Title
        pass
        
    ## \return Album of the song string
    def get_album(self):
        pass

    ## \return Artist of the song string
    def get_artist(self):                        #Get Artist
        pass
    
    ## Returns a 0-5 integer representing the rating
    def get_rating(self):                        #Get Rating
        pass

    ## \return the path of the album art as string (not URI)
    def get_cover_path(self):                    #Get Cover Path
        return ""

    ## \return true if the player is running
    def is_playing(self):                        # Returns Boolean
        pass

    ## \changes song to previous    
    def previous(self ,widget, event):
        pass

    ## \Plays or pauses the song    
    def play(self ,widget, event):
        pass  

    ## \Changes the song to next
    def next(self ,widget, event):
        pass
    
