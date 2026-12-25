"""Every sound of the map, put together from recordings that come with Minecraft. A line: files, loudness, pitch, how far it carries in metres (0: as usual, 16; below zero: it belongs to the player and stays behind only slowly), pitches to choose from.
A gunshot, a crash or an engine is several of these on top of each other: the game picks one file and one pitch for each layer, so nothing sounds twice the same. What has to go on without a seam (engine, wind,
rotor, tyres) is made of recordings that swell and fade by themselves and are started one over the other; nothing is ever cut off."""
n=lambda s,*k:[f'{s}{i}' for i in k];r=range
A=(.95,1.,1.05);B=(.97,1.03);C=(1.,)
E=dict(none=([],1,1,0,C),
    # weapons: the crack, the blast, the push in the chest, the answer of the houses, the thunder behind it, parts and cases
    snap=(['note/snare',*n('item/trident/pierce',1,2)],1.,1.,0,B),shot=(['fireworks/blast1'],1.,1.,0,(.94,.97,1.,1.03,1.06)),kick=(n('mob/enderdragon/hit',1,2,3,4),1.,1.,0,B),
    echo=(['fireworks/blast_far1','fireworks/largeblast_far1'],1.,1.,0,A),roll=(['ambient/weather/thunder3'],1.,1.,0,A),
    brass=(n('block/chain/step',1,2,3,4),1.,1.8,0,(.95,1.1)),magout=(n('block/iron_trapdoor/open',1,2,3),1.,1.5,0,B),magin=(n('block/iron_door/close',1,4),1.,1.7,0,B),rack=(n('block/iron_door/open',1,3),1.,1.75,0,B),
    # where a bullet ends, and one that goes past the ear
    flesh=(n('entity/player/attack/strong',2,4,6),1.,.8,30,A),stone=(n('dig/stone',1,2,3,4),1.,1.35,45,A),chips=(n('step/gravel',1,2,3,4),1.,1.5,30,A),sheet=(n('mob/zombie/metal',1,2,3),.5,1.7,60,A),zip=(['fireworks/launch1'],.5,1.9,0,(.85,1.)),
    # other people's shots, from their place
    bang=(['fireworks/blast1'],1.,.85,220,(.94,1.,1.06)),crack=(['note/snare'],.7,.9,110,A),tail=(['fireworks/largeblast_far1','fireworks/blast_far1'],.9,1.,330,A),
    # an explosion: the blow, the fire, the ground, what falls down, the echo
    blow=(n('mob/enderdragon/hit',1,2,4),1.,.55,300,B),fire=(n('random/explode',3,4),1.,.72,300,B),ground=(['item/mace/smash_ground_heavy'],1.,.7,300,C),rubble=(['mob/zombie/woodbreak',*n('random/glass',1,3)],.6,.7,120,A),rumble=(['ambient/weather/thunder3'],.8,.85,400,B),
    # cars
    engine=(['mob/camel/ambient3'],.28,1.,-400,(.985,1.,1.015)),growl=(['mob/camel/ambient7'],.17,1.1,-400,(.985,1.,1.015)),passing=(['mob/camel/ambient3'],.35,1.,42,B),tyres=(n('mob/breeze/inhale',1,2),1.,.62,30,B),air=(n('mob/breeze/inhale',1,2),1.,.6,-400,A),
    skid=(n('mob/cat/hiss',2,3),1.,.56,60,(.92,1.,1.1)),squeal=(n('mob/fox/screech',2,3),1.,.5,60,(1.,1.12)),crash=(n('mob/zombie/metal',1,2,3),1.,.68,60,A),crumple=(n('mob/irongolem/damage',1,2),1.,.72,60,A),shards=(n('random/glass',1,2,3),1.,.85,40,A),
    latch=(n('block/iron_door/close',1,4),1.,1.25,0,B),thunk=(n('mob/zombie/wood',1,3),.5,.72,0,B),
    # helicopter (armour and wool, slowed down, ten beats a second: found by comparing every recording with the spectrum of a real rotor; one file each, so that the beat stays even) and police
    rotor=(['item/armor/equip_generic4'],.77,.5,260,C),slap=(['dig/cloth1'],.81,.5,260,C),whip=(['entity/player/attack/strong6'],.10,.5,150,C),flutter=(['mob/bat/takeoff'],.17,.6,150,C),
    siren=(['note/trumpet'],.42,1.,180,C),wail=(['note/flute'],.30,1.,180,C),
    # on foot, and the town around
    heel=(n('step/stone',1,2,3,4,5,6),1.,.92,0,A),grit=(n('step/gravel',1,2,3,4),1.,1.25,0,A),breeze=(n('mob/breeze/idle',1,2,3,4),1.,.5,0,B),road=(n('block/blastfurnace/blastfurnace',1,2,4),1.,.6,0,B))
def times(k):return -(-max(E[k][3],0)//16) or 1      # the server only tells players within 16 m x loudness about a sound: what carries further is asked for this many times louder and made as much softer in the pack
def table():
    o={}
    for k,(fs,v,p,far,js) in E.items():
        q=times(k);o[k]=dict(sounds=[dict(name='minecraft:'+f,volume=round(v/q,4),pitch=round(min(max(p*j,.5),2),3),**({'attenuation_distance':abs(far)} if far else {})) for f in fs for j in js])
    return o
def play(k,at,v=1.,p=1.,who='player'):return f'execute at {at} run playsound ultra:{k} {who} @a[tag=u.hear] ~ ~ ~ {round(v*times(k),3)} {p}'
# each weapon: crack, blast, push (loudness, pitch), then the echo three ticks later and the thunder
GUN=[((.35,1.5),(.55,1.22),(.16,1.5),(.35,1.4),0),((.5,1.2),(.8,.92),(.32,1.2),(.6,1.1),0),((.35,.9),(.8,.62),(.4,.85),(.8,.85),.22),((.5,1.),(.8,.7),(.4,.95),(1.,.9),.34),((.45,1.4),(.75,1.02),(.26,1.35),(.45,1.3),0),((.45,1.1),(.8,.76),(.35,1.05),(.75,1.),.12),((.35,1.6),(.5,1.4),(.13,1.6),(.3,1.5),0)]
BOOM=[('blow',.6),('fire',.55),('ground',.5),('rubble',.5),('rumble',.8)]
