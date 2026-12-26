// Where the frame data lives on screen, and what the height of the real eye means.
// The player sits below the town: eye minus 20 m = seen over the shoulder, 35 = first person, 49 = aiming, 63 = aiming in first person, 78 = in a vehicle (below the world, where the left button is not needed). Above the floor = ordinary Minecraft.
const float OFF[6]=float[6](0.,20.,35.,78.,49.,63.);
// Up to eight players (places 0 to 7). Place 0 has the heights above, and flying high above the ground 293 to 299: four parts of 1.5 m (through the eyes, over the shoulder, and both while aiming) where a metre stands for 64.
// The others have 27 m each from 100 on, all between the blocks: on foot 2.5 m for each way to look, then 5 m for vehicles, a metre standing for 8 and counted from one metre under the road, then the same four parts for flying high.
int slotOf(float y){return y>100.&&y<289.?int((y-100.)/27.)+1:0;}
int partOf(float y){float r=y>289.?y-293.:slotOf(y)>0?y-115.-27.*float(slotOf(y)-1):-1.;return r>=0.&&r<6.?int(r/1.5):-1;}      // flying high: which part, or -1
int modeOf(float y){int p=partOf(y);if(p>=0)return ivec4(2,1,5,4)[p];if(slotOf(y)>0){float r=y-100.-27.*float(slotOf(y)-1);return r<10.?ivec4(1,2,4,5)[int(r/2.5)]:3;}return y>-1.?0:y>-20.?1:y>-35.?2:y>-49.?4:y>-63.?5:3;}
float liftOf(float y,int mode){               // from the height of the real eye to the height above the road
    int p=partOf(y),s=slotOf(y);if(mode==0)return 0.;float b=s>0?100.+27.*float(s-1):278.;
    if(p>=0)return(y-b-15.-1.5*float(p))*64.-y;if(s==0)return OFF[mode];float r=y-b;return(r-(r<10.?2.5*floor(r/2.5):10.))*8.-1.-y;
}
int ownerOf(ivec2 light){return light.x==48?clamp(11-light.y/16,0,7):0;}      // whose numbers a carrier brings: said by its brightness
const float SPARE=1.08,ZOOM=1.42,CLOSE=1.5;  // the picture is drawn a little wider than it is shown: room for the soft turning of the camera (final.vsh); aiming brings everything closer
vec4 mapRect(vec2 screen){       // the map on the finished picture: x, y, size
    float s=clamp(floor(screen.y*.235),160.,320.),m=floor(screen.y*.035);
    return vec4(m,m,s,0.);
}
// The numbers stand in the lowest rows of the picture, one pixel each. The picture is drawn a little wider than it is shown (SPARE), so nobody ever sees them.
const ivec2 DATA=ivec2(512,14);
ivec2 cellAt(int c){return ivec2(c,0);}
// The numbers of the other players stand to the right of one's own, then in the highest rows, then beside those in both places: 448 wide each, with the skin seven rows beside each other.
int blockOf(int slot,int own){return slot==own?0:slot<own?slot+1:slot;}
ivec2 blockAt(int b,vec2 size){if(b==0)return ivec2(0);int n=max((int(size.x)-512)/448,0),m=max(int(size.x)/448,1),h=int(size.y);if(b<=n)return ivec2(64+448*b,0);b-=n+1;int r=b/m;return ivec2(448*(b%m),r%2==0?h-DATA.y*(1+r/2):DATA.y*((r+1)/2));}
// Are they there? A pass that reads the picture itself (copy.fsh) notes it for the last one, in the free row 15 of its own.
bool blockThere(sampler2D s,int b,vec2 size){return distance(texelFetch(s,blockAt(b,size)+cellAt(16),0).rgb*255.,vec3(61.,203.,117.))<2.;}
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
// Which way the picture looks round the compass, from its right-hand side: that is there too when it looks straight up or down
float headingOf(mat4 m){vec4 a=m*vec4(0.,0.,.5,1.),b=m*vec4(1.,0.,.5,1.);vec3 r=b.xyz/b.w-a.xyz/a.w;return atan(-r.z,-r.x);}
// macOS has no glClipControl: there the game projects to -1..1 and the depth picture holds z*.5+.5. The first data cell is drawn at z=.9999, so it tells which of the two it is. Nothing drawn is 0 in both
#define CLIP_Z(s,d) (texelFetch(s,cellAt(0),0).r>.99992?(d)*2.-1.:(d))
