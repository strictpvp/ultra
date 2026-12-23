TOOLS=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
S=$TOOLS; Z=${1:-$(find $TOOLS/../dist/ULTRA -name "resources.zip" | head -1)}; rm -rf $S/rpx; mkdir -p $S/rpx; cd $S/rpx && unzip -q -o $Z 'assets/*/shaders/*' && python3 $S/glsl.py $S/rpx $S 2>&1 | grep -v " ok$" | cut -c1-500 | head -40
