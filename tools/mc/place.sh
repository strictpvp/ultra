# PLACE=7 bash place.sh: one round through every way to look, as the player in that place; pl_7.jpg
export PLACE=${PLACE:-0}; cd "$(dirname "$0")"; bash go.sh 6 1 | head -1; . ./t1.sh; [ $PLACE = 0 ] || { until grep -q "function minecraft:place" client.log; do cmd "/function place"; sleep 1; done; sleep 10; }; cmd "/gamerule minecraft:advance_time false"; get slot ready
far -15000 65000 90 8; shot q0; xdotool key f; sleep 1; shot q1; xdotool key f; sleep 1
xdotool key 1; sleep 1.5; xdotool mousedown 3; sleep 1.5; shot q2; xdotool click 1; sleep .15; shot q3; xdotool mouseup 3; sleep 1; get aim mode cap0
xdotool keydown Shift_L; sleep 1.2; shot q4; xdotool keyup Shift_L; xdotool keydown w; sleep 1.5; shot q5; xdotool keyup w; get x z speed mode
cmd "/function topark"; sleep 4; xdotool keydown w; sleep 1; xdotool keyup w; sleep .4; xdotool click 3; sleep 4; shot q6; xdotool keydown w; sleep 3; shot q7; get st vv mode; xdotool keyup w; sleep 3; xdotool click 3; sleep 4; get st
cmd "/trigger fly"; sleep 2; xdotool keydown space; sleep 5; xdotool keyup space; sleep 1; shot q8; get y mode st flg
SC=640 sheet pl_$PLACE 3x3 q0 q1 q2 q3 q4 q5 q6 q7 q8; grep -i "shader.*fail\|GL error" client.log | head -3; bash stop.sh
