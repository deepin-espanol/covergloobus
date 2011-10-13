AC_INIT(src/covergloobus-config.py)

AM_INIT_AUTOMAKE(covergloobus, 1.7, http://launchpad.net/covergloobus)

AM_SILENT_RULES([yes])

AM_MAINTAINER_MODE

#check for python
AM_PATH_PYTHON
AM_GNU_GETTEXT([external])


#PKG_CHECK_MODULES(PYGTK, pygtk-2.0)
#PKG_CHECK_MODULES(PYXLIB, python-xlib)
AC_SUBST(PYGTK_CFLAGS)
AC_SUBST(PYGTK_LIBS)


#Set PACKAGE PREFIX
if test "x${prefix}" = "xNONE"; then
    prefix=/usr/
fi

AC_DEFINE_UNQUOTED(PACKAGE_DATA_PATH,   "${prefix}/share/covergloobus","Dynamic Data path")
AC_DEFINE_UNQUOTED(BZRNO,               "`bzr revno`","Baazar Revision Number")


AC_CONFIG_FILES([ po/Makefile.in
    Makefile
    src/Makefile
    src/core/Makefile
    src/covers/Makefile
    src/lyrics/Makefile
    src/players/Makefile
    src/players/generic/Makefile
    src/scripts/Makefile
    src/tabs/Makefile
    src/widgets/Makefile
    data/Makefile
    data/themes/Makefile
    data/themes/45Controls/Makefile
    data/themes/BadChoice/Makefile
    data/themes/BadChoice2/Makefile
    data/themes/BadChoice3/Makefile
    data/themes/BoxOfTricks/Makefile
    data/themes/BoxOfTricksMod/Makefile
    data/themes/corner/Makefile
    data/themes/Coversutra/Makefile
    data/themes/Dirty/Makefile
    data/themes/iSticky/Makefile
    data/themes/LucidDark/Makefile
    data/themes/Polaroid/Makefile
    data/themes/Postcard/Makefile
    data/themes/Postcard2/Makefile
    data/themes/simple/Makefile
    data/themes/Vinyl/Makefile
    data/themes/Ibex/Makefile
    data/themes/ToolTip/Makefile
    data/images/Makefile
    data/icons/Makefile
    data/icons/hicolor/Makefile
    data/icons/hicolor/16x16/Makefile
    data/icons/hicolor/16x16/apps/Makefile
    data/icons/hicolor/22x22/Makefile
    data/icons/hicolor/22x22/apps/Makefile
    data/icons/hicolor/24x24/Makefile
    data/icons/hicolor/24x24/apps/Makefile
    data/icons/hicolor/32x32/Makefile
    data/icons/hicolor/32x32/apps/Makefile
    data/icons/hicolor/48x48/Makefile
    data/icons/hicolor/48x48/apps/Makefile
    data/icons/hicolor/64x64/Makefile
    data/icons/hicolor/64x64/apps/Makefile
    data/icons/hicolor/scalable/Makefile
    data/icons/hicolor/scalable/apps/Makefile

])


AC_OUTPUT

echo
echo
echo "           $PACKAGE - $VERSION"
echo
echo
echo "          Prefix .............$prefix"
echo "          Rev no .............`bzr revno`"
echo
echo
echo "Run \"make\" to create the needed files"
echo "then run \"make install\" as root to install the $PACKAGE $VERSION"
echo
echo
