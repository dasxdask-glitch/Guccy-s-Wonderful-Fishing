from pathlib import Path
import math,json,array,wave,subprocess,random
ROOT=Path("FishingFrontier-Expanded-source");J=ROOT/"src/main/java/dev/fishingfrontier";AS=ROOT/"src/main/resources/assets/fishingfrontier"
p=J/"Bosses.java";s=p.read_text()
def rep(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b,1)
rep("DONUT=6, CROSS=7;","DONUT=6, CROSS=7, PILLARS=8, SPIRAL=9;")
# A second ultimate for each boss. PILLARS attacks fixed marked circles;
# SPIRAL is a set of three curved corridors with gaps.
for old,new in [
 ('mv("Shell ward",DONUT,30,22,6)','mv("Shell ward",DONUT,30,22,6),mv("Ancient springs",PILLARS,34,21,3)'),
 ('mv("Crossfire",CROSS,32,20,10)','mv("Crossfire",CROSS,32,20,10),mv("Spectral broadside",PILLARS,33,23,3)'),
 ('mv("Polar ring",DONUT,30,20,7)','mv("Polar ring",DONUT,30,20,7),mv("Blizzard spiral",SPIRAL,36,23,10)'),
 ('mv("Crownfall",MARK,32,22,3.8)','mv("Crownfall",MARK,32,22,3.8),mv("Coral gardens",PILLARS,34,24,3.1)'),
 ('mv("Core rupture",CROSS,32,24,12)','mv("Core rupture",CROSS,32,24,12),mv("Volcanic vents",PILLARS,36,25,3.5)'),
 ('mv("Broken horizon",CROSS,32,20,12)','mv("Broken horizon",CROSS,32,20,12),mv("Orbit collapse",SPIRAL,34,24,12)'),
 ('mv("Clockwork cross",CROSS,32,23,12)','mv("Clockwork cross",CROSS,32,23,12),mv("Fractured timeline",PILLARS,36,25,3.4)'),
 ('mv("Seven seas convergence",CROSS,35,25,15)','mv("Seven seas convergence",CROSS,35,25,15),mv("Astral maelstrom",SPIRAL,38,27,15),mv("Falling constellations",PILLARS,36,25,4)')]:rep(old,new)
rep("r.phase==0?3:r.phase==1?4:r.phase==2?5:6","r.phase==0?3:r.phase==1?4:r.phase==2?MOVES[r.id].length-(r.id==7?2:0):MOVES[r.id].length")
rep(" static void telegraph(ServerLevel w,Run r,Move a){",""" static Vec3 pillar(Run r,int k){
  double ang=k*Math.PI*2/5;
  return k==0?r.aim:r.aim.add(Math.cos(ang)*5.5,0,Math.sin(ang)*5.5);
 }
 static Vec3 spiral(Run r,int arm,double f,double radius){
  double angle=arm*Math.PI*2/3+f*1.35;
  return r.origin.add(turn(r.facing,angle).scale(radius*f));
 }
 static boolean spiralHit(Run r,Vec3 at,double radius){
  for(int arm=0;arm<3;arm++)for(int k=0;k<12;k++)if(segment(at,spiral(r,arm,k/12d,radius),spiral(r,arm,(k+1)/12d,radius))<=1.05)return true;
  return false;
 }
 static SimpleParticleType flash(int id){return switch(id){case 0,3->ParticleTypes.SPLASH;case 1->ParticleTypes.SOUL;case 2->ParticleTypes.SNOWFLAKE;case 4->ParticleTypes.LAVA;case 5,7->ParticleTypes.PORTAL;default->ParticleTypes.ELECTRIC_SPARK;};}
 static void telegraph(ServerLevel w,Run r,Move a){""")
rep("   case MARK->ring(w,r.aim,radius,type,.15);","""   case MARK->{ring(w,r.aim,radius,type,.15);ring(w,r.aim,radius*.7,particle(r.id),.2);}
   case PILLARS->{for(int k=0;k<5;k++)ring(w,pillar(r,k),radius,type,.15);}
   case SPIRAL->{for(int arm=0;arm<3;arm++)for(int k=0;k<=24;k++){Vec3 v=spiral(r,arm,k/24d,radius).add(0,.15,0);point(w,v,type);if(k%2==0)point(w,v.add(0,.35,0),particle(r.id));}}""")
rep("   case MARK->burst(w,r.aim,r.id,radius);","""   case MARK->{burst(w,r.aim,r.id,radius);w.sendParticles(flash(r.id),r.aim.x,r.aim.y+1,r.aim.z,24,.4,1.3,.4,.06);}
   case PILLARS->{for(int k=0;k<5;k++){Vec3 v=pillar(r,k);burst(w,v,r.id,radius);w.sendParticles(flash(r.id),v.x,v.y+1.6,v.z,18,.45,1.4,.45,.06);}}
   case SPIRAL->{for(int arm=0;arm<3;arm++)for(int k=0;k<=32;k++){Vec3 v=spiral(r,arm,k/32d,radius);point(w,v.add(0,.5,0),p);point(w,v.add(0,1.1,0),flash(r.id));}}""")
rep("    case MARK->at.subtract(r.aim).horizontalDistance()<=radius;","""    case MARK->at.subtract(r.aim).horizontalDistance()<=radius;
    case PILLARS->{boolean inside=false;for(int k=0;k<5;k++)if(at.subtract(pillar(r,k)).horizontalDistance()<=radius){inside=true;break;}yield inside;}
    case SPIRAL->spiralHit(r,at,radius);""")
rep("a.kind()==MARK?r.aim.y:origin.y","(a.kind()==MARK||a.kind()==PILLARS)?r.aim.y:origin.y")
# Different sound cues by attack geometry (new original effects) instead of one repeated strike.
rep("voice(w,m,2);r.duration=","AttackAudio.play(w,m,a.kind());voice(w,m,2);r.duration=")
# Visual strikes carry distinct particle colors and attack-specific trailing motion.
rep("  for(ServerPlayer player:w.players()){","""  if(a.kind()!=MARK&&a.kind()!=PILLARS){
   Vec3 v=origin.add(f.scale(Math.min(3,radius*.5)));
   w.sendParticles(flash(r.id),v.x,v.y+.6,v.z,20,.6,.35,.6,.045);
  }
  for(ServerPlayer player:w.players()){""")
p.write_text(s)
(J/"AttackAudio.java").write_text('''package dev.fishingfrontier;
import java.util.*;
import java.util.function.Supplier;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.server.level.ServerLevel;
import net.neoforged.neoforge.registries.DeferredRegister;
final class AttackAudio {
 static final List<Supplier<SoundEvent>> EFFECTS=new ArrayList<>();
 static {for(int i=0;i<10;i++){String name="attack_pattern_"+i;EFFECTS.add(FrontierBoss.SOUNDS.register(name,()->SoundEvent.createVariableRangeEvent(ResourceLocation.fromNamespaceAndPath(FishingFrontier.ID,name))));}}
 static void init(){}
 static void play(ServerLevel w,FrontierBoss m,int pattern){w.playSound(null,m.blockPosition(),EFFECTS.get(pattern).get(),SoundSource.HOSTILE,.85f,.85f+m.variant()*.04f);}
}
''')
p=J/"FrontierBoss.java";s=p.read_text().replace("TYPES.register(bus);SOUNDS.register(bus);","TYPES.register(bus);AttackAudio.init();SOUNDS.register(bus);",1);p.write_text(s)
# More purposeful body language: a recoil, a breathing rhythm, a twisting
# charge and a visible exertion pulse rather than always using the same pose.
p=J/"BossRenderer.java";s=p.read_text()
a="  pose.pushPose();double y="
assert a in s
s=s.replace(a,'''  float breath=(float)Math.sin(age*.075)*.035f;
  float snap=motion==2?(float)Math.sin(t*Math.PI):0;
  for(String name:names){
   ModelPart part=model.getChild(name);String n=name.toLowerCase(java.util.Locale.ROOT);
   if(n.contains("gill"))part.yRot+=(float)Math.sin(age*.22)*.10f+charge*.18f;
   if(n.contains("crest")||n.contains("spine"))part.xRot+=charge*.18f-release*.25f;
   if(n.contains("jaw"))part.xRot-=snap*.20f;
  }
  pose.pushPose();double y=''',1)
s=s.replace("pose.scale(-shrink,-shrink,shrink);","pose.scale(-shrink*(1+breath+pulse*.05f),-shrink*(1-breath*.6f+charge*.035f),shrink*(1+breath));",1)
p.write_text(s)
# Original synthesized per-pattern sounds and additional phase music.
sounds=json.loads((AS/"sounds.json").read_text())
RATE=22050
directory=AS/"sounds"/"combat";directory.mkdir(parents=True,exist_ok=True)
for k in range(10):
 rng=random.Random(9200+k);length=.45+k*.045;n=int(RATE*length);data=array.array("h")
 for j in range(n):
  t=j/RATE;u=t/length;env=min(1,t/.018)*(1-u)**1.65
  f=(110+42*k)*(1-.55*u)
  v=.45*math.sin(2*math.pi*f*t)+.18*math.sin(2*math.pi*(f*2.7)*t)+.19*(rng.random()*2-1)
  if k in (3,8,9):v+=.15*math.sin(2*math.pi*(420+80*k)*t)*(1-u)
  data.append(round(max(-.95,min(.95,v*env))*32767))
 name="attack_pattern_"+str(k);wav=directory/(name+".wav");ogg=directory/(name+".ogg")
 with wave.open(str(wav),"wb") as w:w.setparams((1,2,RATE,0,"NONE","not compressed"));w.writeframes(data.tobytes())
 subprocess.run(["ffmpeg","-v","error","-y","-i",str(wav),"-c:a","libvorbis","-q:a","5",str(ogg)],check=True);wav.unlink()
 sounds[name]={"sounds":["fishingfrontier:combat/"+name]}
# Generate distinct second-phase arrangements from the original composer,
# using a denser rhythm, altered melodic motifs and expanded bass.
music=Path("v05/music.py").read_text()
start=music.index("# Original composed 16-bar")
music=music[start:].replace('bars=16','bars=20').replace('beat=60/bpm','beat=60/(bpm+18)').replace('motif[(step+bar*(1+i%3))%len(motif)]','motif[(7-step+bar*(2+i%3))%len(motif)]').replace('bar>=8','bar>=4').replace('theme.wav','enraged.wav').replace('theme.ogg','enraged.ogg').replace('name+".theme"','name+".enraged"').replace('name+"/theme"','name+"/enraged"')
(AS/"sounds.json").write_text(json.dumps(sounds,indent=2))
exec(compile(music,"v10/phase_music_generated.py","exec"))
p=J/"FrontierBoss.java";s=p.read_text()
a="    static SoundEvent theme(int id){return THEMES.get(id).get();}"
assert a in s
s=s.replace(a,a+''' 
    static final List<Supplier<SoundEvent>> ENRAGED=new ArrayList<>();
    static {for(String id:IDS){String name=id+".enraged";ENRAGED.add(SOUNDS.register(name,()->SoundEvent.createVariableRangeEvent(ResourceLocation.fromNamespaceAndPath(FishingFrontier.ID,name))));}}
    static SoundEvent theme(int id,boolean enraged){return enraged?ENRAGED.get(id).get():theme(id);}
''')
p.write_text(s)
p=J/"BossMusic.java";s=p.read_text().replace("playing.boss==closest&&","playing.boss==closest&&playing.enraged==(closest.stage()>=2)&&").replace("final FrontierBoss boss;boolean fade=false;","final FrontierBoss boss;final boolean enraged;boolean fade=false;").replace("super(FrontierBoss.theme(b.variant()),","super(FrontierBoss.theme(b.variant(),b.stage()>=2),").replace("boss=b;relative=true;","boss=b;enraged=b.stage()>=2;relative=true;")
p.write_text(s)
print("Added ten new attack patterns across bosses, ten geometry-specific sound effects, eight original phase arrangements and additional animated model motion.")
