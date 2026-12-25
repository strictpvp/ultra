TOOLS=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
. ./t1.sh; export SC=640
cmd "/scoreboard players set #heat p0 150"; xdotool key F1; for i in 1 2 3 4 5 6 7 8 9 10 11 12; do sleep 2.4; shot p$i; done; xdotool key F1; get hp st cops heat stun; SC=480 sheet p 4x3 p1 p2 p3 p4 p5 p6 p7 p8 p9 p10 p11 p12
