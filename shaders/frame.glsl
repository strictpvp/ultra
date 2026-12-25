// Where the frame data lives on screen, and what the height of the real eye means.
// The player sits below the town: eye minus 20 m = seen over the shoulder, 35 = first person, 49 = aiming, 63 = aiming in first person, 78 = in a vehicle (below the world, where the left button is not needed). Above the floor = ordinary Minecraft.
const float OFF[6]=float[6](0.,20.,35.,78.,49.,63.);
// Up to four players (places 0 to 3). Place 0 has the heights above; the others have the same ones 100 + 64 x place higher, between the blocks 100 and 292, and in a vehicle 40 m each from 320 on.
// Flying high above the ground: 6 m for each place, from 293 on, in four parts of 1.5 m: through the eyes, over the shoulder, and both while aiming; there a metre stands for 64.
int highOf(float y){return y>292.9&&y<317.?clamp(int((y-293.)/6.),0,3):-1;}
int partOf(float y,int h){return clamp(int((y-293.-6.*float(h))/1.5),0,3);}
int slotOf(float y){int h=highOf(y);if(h>=0)return h;return y>320.?min(int((y-320.)/40.)+1,3):y>100.?min(int(ceil((y-100.)/64.)),3):0;}
int modeOf(float y){int h=highOf(y);if(h>=0)return ivec4(2,1,5,4)[partOf(y,h)];int s=slotOf(y);if(s>0){if(y>320.)return 3;y-=100.+64.*float(s);}return y>-1.?0:y>-20.?1:y>-35.?2:y>-49.?4:y>-63.?5:3;}
float liftOf(float y,int mode){int h=highOf(y);if(h>=0)return(y-293.-6.*float(h)-1.5*float(partOf(y,h)))*64.-y;int s=slotOf(y);return mode==0?0.:OFF[mode]-(s==0?0.:y>320.?368.+40.*float(s):100.+64.*float(s));}      // from the height of the real eye to the height above the road
int ownerOf(ivec2 light){return light.x==48?clamp(11-light.y/16,0,3):0;}      // whose numbers a carrier brings: said by its brightness
const float SPARE=1.08,ZOOM=1.42,CLOSE=1.5;  // the picture is drawn a little wider than it is shown: room for the soft turning of the camera (final.vsh); aiming brings everything closer
vec4 mapRect(vec2 screen){       // the map on the finished picture: x, y, size
    float s=clamp(floor(screen.y*.235),160.,320.),m=floor(screen.y*.035);
    return vec4(m,m,s,0.);
}
// The numbers stand in the lowest rows of the picture, one pixel each. The picture is drawn a little wider than it is shown (SPARE), so nobody ever sees them.
const ivec2 DATA=ivec2(512,14);
ivec2 cellAt(int c){return ivec2(c,0);}
// The numbers of the other players stand to the right of one's own (narrow window: above them), 448 wide each, with the skin seven rows beside each other.
int blockOf(int slot,int own){return slot==own?0:slot<own?slot+1:slot;}
ivec2 blockAt(int b,float width){if(b==0)return ivec2(0);int n=max((int(width)-512)/448,0);return b<=n?ivec2(64+448*b,0):ivec2(448*(b-n-1),DATA.y);}
ivec2 skinOther(ivec2 t){return ivec2((t.y%7)*64+t.x,2+t.y/7);}
// Loose things: each writes its origin, two axis ends (9 numbers) and what it is. From 205 on: panes that are gone, in the last row.
ivec2 propCell(int p,int i){int k=p*10+i+(p>204?4606:512);return ivec2(k%512,k/512);}
ivec2 skinAt(ivec2 t){return ivec2((t.y%8)*64+t.x,5+t.y/8);}      // the skin, 64x64, eight of its rows beside each other
const float PX=.05859375;        // one skin pixel in metres
vec3 float24(float v){           // sign, 7 bit exponent, 16 bit mantissa
    if(abs(v)<1e-18)return vec3(0.);
    float e=floor(log2(abs(v))),m=clamp(floor((abs(v)/exp2(e)-1.)*65536.),0.,65535.);
    return vec3((v<0.?128.:0.)+clamp(e+63.,1.,127.),floor(m/256.),mod(m,256.))/255.;
}
float real(vec3 c){c=round(c*255.);if(c.x<1.)return 0.;
    float e=mod(c.x,128.)-63.;return (c.x>=128.?-1.:1.)*exp2(e)*(1.+(c.y*256.+c.z)/65536.);}
// macOS has no glClipControl: there the game projects to -1..1 and the depth picture holds z*.5+.5. The first data cell is drawn at z=.9999, so it tells which of the two it is. Nothing drawn is 0 in both
#define CLIP_Z(s,d) (texelFetch(s,cellAt(0),0).r>.99992?(d)*2.-1.:(d))
