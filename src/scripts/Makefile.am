#We create the config.py file from the template config.py.in 
#replacing the variable names for the good ones
SUBDIRS = lyrics players tabs

do_subst = sed \
	-e s![@]PYTHON[@]![@]PYTHON[@]! 	\
	-e s![@]prefix[@]!$(prefix)!g		\
	-e s![@]datadir[@]!$(datadir)!g		\
	-e s![@]pkgdatadir[@]!$(pkgdatadir)!g	\
	-e s![@]libexecdir[@]!$(libexecdir)!g	\
	-e s![@]libdir[@]!$(libdir)!g		\
	-e s![@]PACKAGE[@]!$(PACKAGE)!g		\
	-e s![@]VERSION[@]!$(VERSION)!g		
	
covergloobusdir = $(prefix)/share/covergloobus
covergloobus_PYTHON = \
	covergloobus-config.py \
	config.py \
	colors.py \
	ui.py \
	GenericPlayer.py \
	covergloobus.py

bin_SCRIPTS = covergloobus covergloobus-config

CLEANFILES = config.py
EXTRA_DIST = config.py.in covergloobus.in covergloobus-config.in

all: all-am
	$(do_subst) config.py.in > config.py
	$(do_subst) covergloobus.in > covergloobus
	$(do_subst) covergloobus-config.in > covergloobus-config


