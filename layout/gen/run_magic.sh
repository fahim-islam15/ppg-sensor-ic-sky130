#!/bin/bash
# run a magic batch script inside layout/mag
cd "$(dirname "$0")/../mag"
exec magic -dnull -noconsole -rcfile /usr/local/share/pdk/sky130A/libs.tech/magic/sky130A.magicrc "$@"
