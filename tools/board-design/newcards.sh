#!/bin/sh
# Turn circuits from projects.py into finished cards:  ./newcards.sh 102 103
cd "$(dirname "$0")" && python3 build.py "$@" && python3 silk.py "$@" && python3 brand.py "$@" && python3 back.py "$@" && python3 pexport.py
