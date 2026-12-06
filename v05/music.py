from pathlib import Path
import math,random,subprocess,wave,struct,json,array
ROOT=Path("FishingFrontier-Expanded-source")
J=ROOT/"src/main/java/dev/fishingfrontier"
AS=ROOT/"src/main/resources/assets/fishingfrontier"
(J/"BossMusic.java").write_text('''package dev.fishingfrontier;

import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;

@EventBusSubscriber(modid=FishingFrontier.ID,value=Dist.CLIENT)
public final class BossMusic {
 private static Loop playing;
 @SubscribeEvent public static void tick(ClientTickEvent.Post event){
  Minecraft mc=Minecraft.getInstance();
  if(mc.level==null||mc.player==null){
   if(playing!=null){mc.getSoundManager().stop(playing);playing=null;}return;
  }
  if(mc.player.tickCount%10!=0)return;
  FrontierBoss closest=null;double best=48*48;
  for(FrontierBoss boss:mc.level.getEntitiesOfClass(FrontierBoss.class,mc.player.getBoundingBox().inflate(48))){
   if(!boss.isAlive()||!boss.fighting())continue;
   double d=mc.player.distanceToSqr(boss);
   if(d<best){best=d;closest=boss;}
  }
  if(closest==null){if(playing!=null)playing.fade=true;return;}
  if(playing!=null&&!playing.isStopped()&&playing.boss==closest&&mc.getSoundManager().isActive(playing)){
   playing.fade=false;mc.getMusicManager().stopPlaying();return;
  }
  if(playing!=null)mc.getSoundManager().stop(playing);
  mc.getMusicManager().stopPlaying();
  playing=new Loop(closest);mc.getSoundManager().play(playing);
 }
 static final class Loop extends AbstractTickableSoundInstance{
  final FrontierBoss boss;boolean fade=false;
  Loop(FrontierBoss b){
   super(FrontierBoss.theme(b.variant()),SoundSource.MUSIC,RandomSource.create());
   boss=b;relative=true;attenuation=SoundInstance.Attenuation.NONE;looping=true;delay=0;volume=.001f;pitch=1f;
  }
  @Override public boolean canStartSilent(){return true;}
  @Override public void tick(){
   if(!boss.isAlive()||boss.isRemoved()||!boss.fighting())fade=true;
   volume=fade?Math.max(0,volume-.025f):Math.min(.70f,volume+.018f);
   if(fade&&volume<=.001f)stop();
  }
 }
}
''',encoding="utf-8")
# Original composed 16-bar instrumental loops. Separate motifs, modes,
# tempos, arrangements and percussion; no audio from other mods is used.
RATE=22050
ids=["river_guardian","sunken_captain","frostjaw","drowned_king","magma_colossus","void_angler","timekeeper","primordial_leviathan"]
# Each degree is semitones above the tonic; chord roots and melodies are original.
spec=[
 (106,45,[0,3,7,10,12,10,7,5],[0,5,3,7], "marimba"),
 (138,50,[0,7,3,2,0,10,7,3],[0,8,5,7], "reed"),
 (152,52,[0,2,7,10,9,7,5,2],[0,3,10,7], "bell"),
 (116,43,[0,7,10,12,7,5,3,2],[0,8,3,5], "brass"),
 (156,40,[0,0,6,7,3,0,10,6],[0,1,6,7], "brass"),
 (128,47,[0,6,10,7,3,11,6,2],[0,6,3,1], "glass"),
 (144,48,[0,3,7,2,10,5,8,2],[0,9,5,7], "bell"),
 (164,38,[0,7,12,10,3,7,14,12],[0,8,3,7], "brass")
]
def freq(note):return 440*2**((note-69)/12)
def note(out,start,length,midi,amp,voice):
    pos=int(start*RATE);n=max(1,int(length*RATE));f=freq(midi);phase=0
    attack=.012 if voice in ("bell","marimba") else .045
    for j in range(n):
        t=j/RATE;u=j/n;a=2*math.pi*f*t
        env=min(1,t/attack)*min(1,(length-t)/.10)
        if voice=="bell":v=(math.sin(a)+.38*math.sin(2.01*a)+.17*math.sin(3.48*a))*math.exp(-3.3*t)
        elif voice=="marimba":v=(math.sin(a)+.22*math.sin(a*4.02))*math.exp(-5*t)
        elif voice=="reed":v=(math.sin(a)+.31*math.sin(2*a)+.18*math.sin(3*a))*(.9+.1*math.sin(t*31))
        elif voice=="brass":v=(math.sin(a)+.42*math.sin(2*a)+.20*math.sin(3*a)+.11*math.sin(4*a))*(.86+.14*math.sin(t*19))
        elif voice=="glass":v=math.sin(a+.75*math.sin(a*2.013))+.21*math.sin(a*.5)
        elif voice=="bass":v=math.sin(a)+.22*math.sin(2*a)
        else:v=.65*math.sin(a)+.21*math.sin(2*a)+.14*math.sin(3*a)
        out[(pos+j)%len(out)]+=amp*v*env
def drum(out,start,kind,amp,rng):
    pos=int(start*RATE);n=int(RATE*(.23 if kind==0 else .13))
    for j in range(n):
        t=j/RATE
        if kind==0:v=math.sin(2*math.pi*(42*t+5*(1-math.exp(-t*28))))*math.exp(-t*19)
        elif kind==1:v=(rng.random()*2-1)*math.exp(-t*29)*.7+math.sin(2*math.pi*155*t)*math.exp(-t*37)*.3
        else:v=(rng.random()*2-1)*math.exp(-t*65)*.32
        out[(pos+j)%len(out)]+=v*amp
sounds=json.loads((AS/"sounds.json").read_text())
for i,(name,sp) in enumerate(zip(ids,spec)):
    bpm,root,motif,roots,voice=sp;beat=60/bpm;bars=16;duration=bars*4*beat
    out=array.array("f",[0])*int(duration*RATE);rng=random.Random(7461+i)
    for bar in range(bars):
        start=bar*4*beat;chord=roots[(bar//2)%4];r=root+chord
        third=3 if chord in (0,3,5,6,9) else 4
        # Held low ensemble with deliberate harmonic movement.
        for semitone,amp in ((0,.036),(third,.027),(7,.033)):
            note(out,start,beat*3.92,r+12+semitone,amp,"pad")
        for step in range(8):
            t=start+step*beat*.5
            if (step+i)%4!=3 or bar%4==3:
                note(out,t,beat*.44,r+(0 if step%4<2 else 7),.09 if i!=6 else .065,"bass")
            # Tension builds in the second half: higher counter-melody and denser drums.
            if (step+i)%3!=1:
                deg=motif[(step+bar*(1+i%3))%len(motif)]
                note(out,t,beat*(.42 if i in (0,2,6) else .74),root+24+deg+(12 if bar>=12 and step%4==0 else 0),.075,voice)
            if step%2==0 or i in (1,4,7):
                drum(out,t,0 if step in (0,4) else 1 if step in (2,6) else 2,.15 if step in (0,4) else .06,rng)
            if bar>=8 and step%2==1:drum(out,t,2,.07,rng)
        if bar%4==3:
            for k,deg in enumerate((7,10,12,7)):note(out,start+(2+k*.5)*beat,beat*.65,root+24+deg,.055,"glass")
    peak=max(abs(v) for v in out) or 1
    gain=min(2.5,.87/peak);pcm=array.array("h",(int(max(-.98,min(.98,v*gain))*32767) for v in out))
    directory=AS/"sounds"/name;directory.mkdir(parents=True,exist_ok=True)
    wav=directory/"theme.wav";ogg=directory/"theme.ogg"
    with wave.open(str(wav),"wb") as w:w.setparams((1,2,RATE,0,"NONE","not compressed"));w.writeframes(pcm.tobytes())
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(wav),"-c:a","libvorbis","-q:a","5",str(ogg)],check=True);wav.unlink()
    sounds[name+".theme"]={"sounds":[{"name":"fishingfrontier:"+name+"/theme","stream":True}]}
    print(name+": "+str(round(duration,1))+"s original theme")
(AS/"sounds.json").write_text(json.dumps(sounds,indent=2))
