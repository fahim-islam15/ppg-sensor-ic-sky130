#!/bin/bash
# run a magic batch script inside layout/magic (.magicrc there finds the PDK and the block folders)
cd "$(dirname "$0")/../magic"
exec magic -dnull -noconsole -rcfile .magicrc "$@"
