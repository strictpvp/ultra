TOOLS=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
. ./t1.sh; cmd "/function ${1:-tocar}"; sleep 2.2; xdotool click 3; burst 16 .17; SC=480 strip e1 4x4; get st how vk
