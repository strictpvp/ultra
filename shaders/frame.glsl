// Where the frame data lives on screen, and what the height of the real eye means.
// The player sits below the town: eye minus 32 m = seen over the shoulder, 48 = first person, 62 = aiming, 78 = in a vehicle (below the world, where the left button is not needed). Above the floor = ordinary Minecraft.
const float OFF[5]=float[5](0.,32.,48.,78.,62.);
int modeOf(float y){return y>-1.?0:y>-32.?1:y>-48.?2:y>-62.?4:3;}
const float SPARE=1.08,ZOOM=1.42;  // the picture is drawn a little wider than it is shown: room for the soft turning of the camera (final.vsh); aiming brings everything closer
vec4 mapRect(vec2 screen){       // x, y, size
    float s=clamp(floor(screen.y*.235),160.,320.),m=floor(screen.y*.035);
    return vec4(m,m,s,0.);
}
ivec2 cellAt(int c){return ivec2(2*(c%80),2*(c/80));}
// Loose things: each writes its origin, two axis ends (9 numbers) and what it is.
ivec2 propCell(int p,int i){int k=p*10+i;return ivec2(2*(k%80),74+2*(k/80));}
const ivec2 SKIN=ivec2(0,8);     // 64x64 skin copy inside the map
const float PX=.05859375;        // one skin pixel in metres
vec3 float24(float v){           // sign, 7 bit exponent, 16 bit mantissa
    if(abs(v)<1e-18)return vec3(0.);
    float e=floor(log2(abs(v))),m=clamp(floor((abs(v)/exp2(e)-1.)*65536.),0.,65535.);
    return vec3((v<0.?128.:0.)+clamp(e+63.,1.,127.),floor(m/256.),mod(m,256.))/255.;
}
float real(vec3 c){c=round(c*255.);if(c.x<1.)return 0.;
    float e=mod(c.x,128.)-63.;return (c.x>=128.?-1.:1.)*exp2(e)*(1.+(c.y*256.+c.z)/65536.);}
