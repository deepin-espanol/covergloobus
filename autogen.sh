#!/bin/bash

aclocal -I m4
autoconf
automake --add-missing --copy
echo Running configure with arguments "$@"
./configure $@
