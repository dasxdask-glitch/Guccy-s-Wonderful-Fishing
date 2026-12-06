from pathlib import Path
import math,json,random,subprocess,wave,struct
ROOT=Path("FishingFrontier-Expanded-source")
J=ROOT/"src/main/java/dev/fishingfrontier"
AS=ROOT/"src/main/resources/assets/fishingfrontier"
def edit(name,fn):
    p=J/name;p.write_text(fn(p.read_text()),encoding="utf-8")
def rep(s,a,b):
    if a not in s:raise RuntimeError("Missing combat anchor: "+a[:120])
    return s.replace(a,b,1)
def entity(s):
    s=rep(s,"import java.util.ArrayList;","""import java.util.ArrayList;
import net.minecraft.network.syncher.*;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.resources.ResourceLocation;""")
    s=rep(s,"    static void register(IEventBus bus)",'''    private static final EntityDataAccessor<Integer> MOTION=SynchedEntityData.defineId(FrontierBoss.class,EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> STAGE=SynchedEntityData.defineId(FrontierBoss.class,EntityDataSerializers.INT);
    static final DeferredRegister<SoundEvent> SOUNDS=DeferredRegister.create(Registries.SOUND_EVENT,FishingFrontier.ID);
    static final List<Supplier<SoundEvent>> VOICES=new ArrayList<>();
    static {for(String id:IDS)for(String cue:new String[]{"awaken","charge","impact","phase","defeat"}){
      String name=id+"."+cue;VOICES.add(SOUNDS.register(name,()->SoundEvent.createVariableRangeEvent(ResourceLocation.fromNamespaceAndPath(FishingFrontier.ID,name))));
    }}
    static SoundEvent voice(int id,int cue){return VOICES.get(id*5+cue).get();}
    @Override protected void defineSynchedData(SynchedEntityData.Builder b){super.defineSynchedData(b);b.define(MOTION,0);b.define(STAGE,0);}
    void motion(int v){entityData.set(MOTION,v);}
    int motion(){return entityData.get(MOTION);}
    void stage(int v){entityData.set(STAGE,v);}
    int stage(){return entityData.get(STAGE);}
    static void register(IEventBus bus)''')
    return rep(s,"TYPES.register(bus);bus.addListener","TYPES.register(bus);SOUNDS.register(bus);bus.addListener")
edit("FrontierBoss.java",entity)
def combat(s):
    s=rep(s,"Vec3 aim=Vec3.ZERO;","Vec3 aim=Vec3.ZERO; int transition=0,recovery=0,echo=0,wave=0; Vec3 echoAt=Vec3.ZERO,waveAt=Vec3.ZERO; final Set<UUID> waveHits=new HashSet<>();")
    s=rep(s,'say(p,Expansion.BOSSES[id]+" has awakened!");','voice(w,m,0);say(p,Expansion.BOSSES[id]+" has awakened!");')
    s=rep(s,"case 0->b.contains(\"river\");","case 0->w.dimension().equals(Level.OVERWORLD);").replace('case 2->b.contains("frozen");','case 2->b.contains("frozen")||b.contains("snow")||b.contains("ice");').replace('case 6->Events.name(w).equals("Time Fracture");','case 6->w.dimension().equals(Level.OVERWORLD);')
    s=rep(s,"r.bar.setProgress(m.getHealth()/m.getMaxHealth());",'r.bar.setProgress(m.getHealth()/m.getMaxHealth());r.bar.setName(Component.literal(Expansion.BOSSES[r.id]+"  |  Phase "+(r.phase+1)));')
    # Phase changes alter attack selection, attack radius, and introduce delayed secondary hazards.
    i=s.index("  int phase=m.getHealth()");j=s.index("  if(dist>5.5)",i)
    s=s[:i]+'''  float hp=m.getHealth()/m.getMaxHealth();
  int phase=r.id==7&&hp<.15f?3:hp<.35f?2:hp<.70f?1:0;
  if(phase!=r.phase){r.phase=phase;m.stage(phase);r.transition=36;r.windup=0;r.recovery=0;r.cooldown=25;r.echo=0;r.wave=0;m.motion(3);voice(w,m,3);say(target,Expansion.BOSSES[r.id]+" enters phase "+(phase+1)+"!");}
  if(r.transition>0){m.setDeltaMovement(Vec3.ZERO);if(r.transition%3==0){double rad=1+(36-r.transition)*.14;ring(w,m.position(),rad,particle(r.id),r.transition*.035);ring(w,m.position(),rad,ParticleTypes.END_ROD,1.1);}if(--r.transition==0)m.motion(0);return;}
  if(r.wave>0){double rad=(18-r.wave)*.43+.75;ring(w,r.waveAt,rad,particle(r.id),.15);ring(w,r.waveAt,rad,ParticleTypes.END_ROD,.4);
   for(ServerPlayer p:w.players())if(!p.isCreative()&&!p.isSpectator()&&p.isAlive()&&Math.abs(p.getY()-r.waveAt.y)<2.5&&Math.abs(p.position().subtract(r.waveAt).horizontalDistance()-rad)<.7&&r.waveHits.add(p.getUUID()))p.hurt(w.damageSources().mobAttack(m),3+r.id+r.phase);
   r.wave--;}
  if(r.echo>0){if(r.echo%4==0)ring(w,r.echoAt,2.1,particle(r.id),.2);if(--r.echo==0){ring(w,r.echoAt,2.1,ParticleTypes.END_ROD,.55);w.sendParticles(particle(r.id),r.echoAt.x,r.echoAt.y+.65,r.echoAt.z,40,1.1,.7,1.1,.1);for(ServerPlayer p:w.players())if(!p.isCreative()&&!p.isSpectator()&&p.distanceToSqr(r.echoAt.x,r.echoAt.y,r.echoAt.z)<9)p.hurt(w.damageSources().mobAttack(m),3+r.id+r.phase);}}
  if(r.recovery>0){m.setDeltaMovement(Vec3.ZERO);if(--r.recovery==0)m.motion(0);return;}
  if(r.windup>0){m.setDeltaMovement(Vec3.ZERO);if(r.windup%3==0)telegraph(w,r);if(--r.windup==0){m.motion(2);strike(w,r);r.recovery=14;r.cooldown=Math.max(24,78-r.id*3-r.phase*13);
   if(r.phase>=1&&(r.id==0||r.id==3||r.id==4||r.id==7)){r.wave=18;r.waveAt=m.position();r.waveHits.clear();}
   if(r.phase>=1&&(r.id==1||r.id==2||r.id==5||r.id==6||r.id==7)){r.echo=24-r.phase*3;r.echoAt=target.position();}
  }return;}
'''+s[j:]
    s=rep(s,'r.attack=r.sequence++%MOVES[r.id].length;', 'r.attack=r.sequence++%Math.min(MOVES[r.id].length,r.phase==0?2:r.phase==1?3:4);')
    s=rep(s,"r.windup=32-r.phase*5;telegraph(w,r);","r.windup=38-r.phase*4;m.motion(1);telegraph(w,r);")
    s=rep(s,"w.playSound(null,m.blockPosition(),SoundEvents.AMETHYST_BLOCK_CHIME,SoundSource.HOSTILE,1f,.65f+r.id*.04f);","voice(w,m,1);")
    s=rep(s," static SimpleParticleType particle",''' static void voice(ServerLevel w,FrontierBoss m,int cue){w.playSound(null,m.blockPosition(),FrontierBoss.voice(m.variant(),cue),SoundSource.HOSTILE,1.15f,1f);}
 static void ring(ServerLevel w,Vec3 c,double radius,SimpleParticleType type,double y){int count=Math.max(18,Math.min(56,(int)(radius*10)));for(int i=0;i<count;i++){double a=i*Math.PI*2/count;w.sendParticles(type,c.x+Math.cos(a)*radius,c.y+y,c.z+Math.sin(a)*radius,1,0,0,0,0);}}
 static SimpleParticleType particle''')
    s=rep(s,"case 0,3->ParticleTypes.SPLASH","case 0,3->ParticleTypes.BUBBLE_POP").replace("case 5,7->ParticleTypes.PORTAL","case 5,7->ParticleTypes.REVERSE_PORTAL")
    s=rep(s,"  if(line(r)){Vec3 d=b.subtract(a);","  ring(w,a,1.2+(38-r.windup)*.035,p,.9);\n  if(line(r)){Vec3 d=b.subtract(a);")
    s=rep(s,"w.sendParticles(p,v.x,v.y+.5,v.z,1,.04,.05,.04,0);","w.sendParticles(p,v.x,v.y+.5,v.z,1,.04,.05,.04,0);if(i%3==0)w.sendParticles(ParticleTypes.END_ROD,v.x,v.y+.5,v.z,1,0,0,0,0);")
    s=rep(s,"  w.playSound(null,m.blockPosition(),SoundEvents.GENERIC_EXPLODE.value(),SoundSource.HOSTILE,.65f,.85f+r.id*.04f);","""  voice(w,m,2);ring(w,center,rad,particle(r.id),.25);ring(w,center,rad*.8,ParticleTypes.END_ROD,.65);
  if(line(r)){Vec3 beam=aim.subtract(start);for(int i=0;i<=36;i++){Vec3 v=start.add(beam.scale(i/36d));w.sendParticles(particle(r.id),v.x,v.y+.7,v.z,4,.18,.18,.18,0);w.sendParticles(ParticleTypes.END_ROD,v.x,v.y+.7,v.z,1,0,0,0,0);}}
  else if(r.id==2||r.id==4){for(int i=0;i<10;i++){double a=i*Math.PI/5;for(int y=0;y<5;y++)w.sendParticles(particle(r.id),center.x+Math.cos(a)*rad*.65,center.y+y*.4,center.z+Math.sin(a)*rad*.65,2,.1,.05,.1,.01);}}
  else if(r.id==5||r.id==6||r.id==7){for(int i=0;i<36;i++){double a=i*.39;double rr=rad*i/36;w.sendParticles(particle(r.id),center.x+Math.cos(a)*rr,center.y+.4+i*.035,center.z+Math.sin(a)*rr,2,0,0,0,.01);}}""")
    s=rep(s,"int id=m.variant();Run r=ACTIVE.remove(m.getUUID());","int id=m.variant();voice(w,m,4);w.sendParticles(particle(id),m.getX(),m.getY()+1,m.getZ(),90,1.8,1.3,1.8,.12);Run r=ACTIVE.remove(m.getUUID());")
    return s
edit("Bosses.java",combat)
def render(s):
    s=rep(s,"final int id; final ModelPart model;","final int id; final ModelPart model; final ModelPart glow; final List<String> glowing=new ArrayList<>();")
    s=rep(s,"model=create(id);}","model=create(id);glow=model;}")
    s=rep(s,'if(name.startsWith("fin"))','if(tile==3)glowing.add(name);if(name.startsWith("fin"))')
    i=s.index("  float age=mob.tickCount");j=s.index("  pose.popPose();super.render",i)
    s=s[:i]+'''  float age=mob.tickCount+partial;int motion=mob.motion(),phase=mob.stage();
  float wind=motion==1?1f:motion==2?-.7f:motion==3?.6f:0;
  float swim=(float)Math.sin(age*(.14+phase*.025));
  for(String f:fins){ModelPart p=model.getChild(f);p.zRot=(swim*.22f+wind*.35f)*(f.endsWith("-1")?-1:1);}
  for(int i=0;i<tails.size();i++)model.getChild(tails.get(i)).yRot=(float)Math.sin(age*.17-i*.65)*(.20f+phase*.05f)+wind*.17f;
  for(String a:arms)model.getChild(a).xRot=(float)Math.sin(age*.11+(a.endsWith("-1")?0:3.14))*.16f-wind*.95f;
  if(model.hasChild("jaw"))model.getChild("jaw").xRot=motion==1?.24f:motion==2?.43f:.025f*swim;
  if(model.hasChild("lure"))model.getChild("lure").yRot=swim*.18f;
  if(id==6&&model.hasChild("handV")){model.getChild("handV").zRot=age*.08f;model.getChild("handH").zRot=age*.03f;}
  pose.pushPose();pose.translate(0,(id==1||id==3||id==4||id==6?.28:.72)+Math.sin(age*.10)*.065+(motion==3?.16*Math.sin(age*.4):0),0);
  pose.mulPose(Axis.YP.rotationDegrees(180-yaw));pose.mulPose(Axis.XP.rotationDegrees(wind*(id==0||id==2||id==5||id==7?12:5)));pose.scale(-1,-1,1);
  model.render(pose,buffers.getBuffer(RenderType.entityCutoutNoCull(getTextureLocation(mob))),light,mob.hurtTime>0?OverlayTexture.pack(0,OverlayTexture.v(true)):OverlayTexture.NO_OVERLAY);
  var bright=buffers.getBuffer(RenderType.entityCutoutNoCull(getTextureLocation(mob)));
  for(String name:glowing)model.getChild(name).render(pose,bright,0xF000F0,OverlayTexture.NO_OVERLAY);
'''+s[j:]
    return s
edit("BossRenderer.java",render)
# Original synthesized, distinct sound cues, written as actual Minecraft Ogg Vorbis assets.
ids=["river_guardian","sunken_captain","frostjaw","drowned_king","magma_colossus","void_angler","timekeeper","primordial_leviathan"]
cues=["awaken","charge","impact","phase","defeat"]
sounds={}
rate=22050
for i,name in enumerate(ids):
    directory=AS/"sounds"/name;directory.mkdir(parents=True,exist_ok=True)
    for k,cue in enumerate(cues):
        duration=[1.55,1.05,.48,1.8,1.35][k];n=int(rate*duration)
        rng=random.Random(i*19+k);base=[65,110,184,82,49,135,280,42][i];data=bytearray()
        for j in range(n):
            t=j/rate;u=j/n;env=min(1,t/.045)*max(0,1-u)**(.65 if k in (0,3) else 1.8)
            f=base*(1+(.5*u if k in (1,3) else -.34*u));a=2*math.pi*f*t
            if i in (0,3):v=math.sin(a+.7*math.sin(2*math.pi*7*t))*.55+math.sin(a*1.5)*.24
            elif i==1:v=math.sin(a)*.35+math.sin(a*2.013)*.25+math.sin(a*3.1)*.12
            elif i==2:v=math.sin(a)*.23+math.sin(a*2.7)*.23+math.sin(a*4.12)*.17
            elif i==4:v=math.sin(a)*.66+math.sin(a*.51)*.24+(rng.random()*2-1)*.17
            elif i==5:v=math.sin(a+2*math.sin(a*.51))*.52+math.sin(a*2.03)*.19
            elif i==6:v=math.sin(a)*(.55 if int(t*8)%2==0 else .2)+math.sin(a*3.01)*.18
            else:v=math.sin(a)*.65+math.sin(a*1.501)*.28+math.sin(a*2.01)*.15
            if k==2:v=.65*v+.30*(rng.random()*2-1)*math.exp(-t*13)
            if k==3:v+=.22*math.sin(a*2)*math.sin(t*22)**2
            data+=struct.pack("<h",int(max(-1,min(1,v*env*.72))*32767))
        wav=directory/(cue+".wav")
        with wave.open(str(wav),"wb") as w:w.setparams((1,2,rate,0,"NONE","not compressed"));w.writeframes(data)
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(wav),"-c:a","libvorbis","-q:a","4",str(directory/(cue+".ogg"))],check=True)
        wav.unlink()
        sounds[name+"."+cue]={"subtitle":"subtitles.fishingfrontier."+cue,"sounds":[{"name":"fishingfrontier:"+name+"/"+cue,"stream":False}]}
(AS/"sounds.json").write_text(json.dumps(sounds,indent=2))
lang=AS/"lang/en_us.json";d=json.loads(lang.read_text())
for cue in cues:d["subtitles.fishingfrontier."+cue]="Boss "+cue
lang.write_text(json.dumps(d,indent=2))
print("Added synchronized attack poses, expanding shockwaves, delayed hazards, phase transitions and 40 original synthesized sound cues.")
