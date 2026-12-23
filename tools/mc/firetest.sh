TOOLS=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
. ./t1.sh; xdotool key F1; xdotool mousedown 3; sleep .8; xdotool mousedown 1; sleep .6; shot d1; xdotool mouseup 1 mouseup 3; sleep .4; xdotool key q; sleep .9;shot d2; xdotool key F1; SC=700 sheet d 2x1 d1 d2
