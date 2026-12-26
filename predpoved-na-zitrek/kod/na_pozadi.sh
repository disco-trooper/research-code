#!/bin/bash
# spustí přípravu listů odpojeně od terminálu, přežije konec sezení
cd "$(dirname "$0")/.."; pgrep -f kod/priprava.py >/dev/null && { echo "už běží"; exit; }
UV_CACHE_DIR=/tmp/uv-cache /usr/bin/perl -MPOSIX -e 'fork and exit; setsid; fork and exit; open STDIN,"</dev/null"; open STDOUT,">>data/priprava.out"; open STDERR,">&STDOUT"; exec @ARGV' "$(command -v uv || echo ~/.local/bin/uv)" run --with pillow --with numpy python kod/priprava.py
