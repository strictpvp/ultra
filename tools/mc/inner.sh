TOOLS=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
echo $DISPLAY > $TOOLS/mc/display
cd $TOOLS/mc; exec python3 launch.py
