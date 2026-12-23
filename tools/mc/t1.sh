TOOLS=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
cd $TOOLS/mc; . ./env.sh
# n pictures in a row with the game's own screenshot key, every k seconds
burst(){ rm -f screenshots/*.png fr_*.png; for i in $(seq $1); do xdotool key F2; sleep ${2:-.1}; done; }
strip(){ sleep .6; n=0; for f in $(ls -tr screenshots/*.png); do mv $f fr_$(printf %02d $n).png; n=$((n+1)); done; ffmpeg -v error -y -framerate 1 -pattern_type glob -i "fr_*.png" -vf "${CROP:-null},scale=${SC:-400}:-1,tile=$2" -frames:v 1 $1.jpg; echo "$n pictures"; }
far(){ cmd "/function go {x:$1,z:$2,w:$3,p:$4}"; sleep ${W:-5}; }
