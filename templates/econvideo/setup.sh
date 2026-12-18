#!/bin/sh
# one time per session: python packages and the Archivo fonts used on the cards
pip install --break-system-packages -q cairocffi fonttools brotli pycountry
mkdir -p ~/.fonts
HERE=$(cd "$(dirname "$0")" && pwd)
python3 - "$HERE" <<'PY'
import sys, os
from fontTools.ttLib import TTFont
here = sys.argv[1]
for w in ('800', '900'):
    f = TTFont(os.path.join(here, '..', 'top10', f'archivo-latin-{w}-normal.woff2'))
    f.flavor = None
    f.save(os.path.expanduser(f'~/.fonts/archivo-{w}.ttf'))
PY
fc-cache -f >/dev/null 2>&1
ls /usr/share/fonts/truetype/noto/NotoColorEmoji.ttf >/dev/null && echo "setup ok"
