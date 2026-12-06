from pathlib import Path
import math
ROOT=Path("FishingFrontier-Expanded-source")
J=ROOT/"src/main/java/dev/fishingfrontier"
def edit(name,fn):
    p=J/name;p.write_text(fn(p.read_text()),encoding="utf-8")
def rep(s,a,b):
    if a not in s:raise RuntimeError("Missing combat anchor: "+a[:120])
    return s.replace(a,b,1)
def entity(s):
    s=rep(s,"    private static final EntityDataAccessor<Integer> MOTION=",'''    private static final EntityDataAccessor<Integer> ATTACK=SynchedEntityData.defineId(FrontierBoss.class,EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> FRAME=SynchedEntityData.defineId(FrontierBoss.class,EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> FIGHTING=SynchedEntityData.defineId(FrontierBoss.class,EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Integer> MOTION=''')
    s=rep(s,"    static SoundEvent voice(int id,int cue)",'''    static final List<Supplier<SoundEvent>> THEMES=new ArrayList<>();
    static {for(String id:IDS){String name=id+".theme";THEMES.add(SOUNDS.register(name,()->SoundEvent.createVariableRangeEvent(ResourceLocation.fromNamespaceAndPath(FishingFrontier.ID,name))));}}
    static SoundEvent theme(int id){return THEMES.get(id).get();}
    void animation(int attack,int frame){entityData.set(ATTACK,attack);entityData.set(FRAME,frame);}
    int attack(){return entityData.get(ATTACK);}
    int frame(){return entityData.get(FRAME);}
    void fighting(boolean active){entityData.set(FIGHTING,active);}
    boolean fighting(){return entityData.get(FIGHTING);}
    static SoundEvent voice(int id,int cue)''')
    s=rep(s,"b.define(MOTION,0);b.define(STAGE,0);","b.define(MOTION,0);b.define(STAGE,0);b.define(ATTACK,0);b.define(FRAME,0);b.define(FIGHTING,false);")
    return s
edit("FrontierBoss.java",entity)
def combat(s):
    s=rep(s,"Vec3 aim=Vec3.ZERO;","Vec3 aim=Vec3.ZERO; int combo=0,duration=1,elapsed=0,hazard=0; Vec3 origin=Vec3.ZERO,facing=new Vec3(0,0,1); final Set<UUID> dashHits=new HashSet<>();")
    i=s.index(" static final String[][] MOVES=");j=s.index(" static boolean summon",i)
    s=s[:i]+''' // Each pattern has its own telegraph geometry and collision test.
 static final int SWEEP=0, DASH=1, FAN=2, BEAM=3, MARK=4, WAVE=5, DONUT=6, CROSS=7;
 record Move(String name,int kind,int windup,int recovery,double radius){}
 static Move mv(String n,int k,int w,int r,double d){return new Move(n,k,w,r,d);}
 static final Move[][] MOVES={
  {mv("Shell sweep",SWEEP,24,15,4.1),mv("Reef charge",DASH,28,17,9),mv("Bubble geyser",MARK,30,13,2.7),mv("River surge",WAVE,26,17,8),mv("Shell ward",DONUT,30,22,6)},
  {mv("Anchor crescent",SWEEP,23,14,4.4),mv("Phantom broadside",FAN,27,17,10),mv("Deck rush",DASH,25,16,10),mv("Ghost cannon",MARK,28,15,3.0),mv("Crossfire",CROSS,32,20,10)},
  {mv("Glacier bite",DASH,24,16,11),mv("Ice fan",FAN,26,14,11),mv("Crystal eruption",MARK,30,17,3.2),mv("Frozen wake",BEAM,27,13,12),mv("Polar ring",DONUT,30,20,7)},
  {mv("Royal sweep",SWEEP,24,14,4.8),mv("Coral volley",FAN,29,17,12),mv("Royal whirlpool",DONUT,30,17,7),mv("Tidal judgment",WAVE,28,19,10),mv("Crownfall",MARK,32,22,3.8)},
  {mv("Basalt smash",SWEEP,28,18,5),mv("Ember barrage",FAN,30,15,11),mv("Lava fissure",BEAM,30,16,13),mv("Caldera ring",WAVE,29,20,10),mv("Core rupture",CROSS,32,24,12)},
  {mv("Gravity well",DONUT,28,17,7),mv("Void beam",BEAM,28,15,14),mv("Astral rush",DASH,25,16,12),mv("Falling stars",MARK,30,16,3.4),mv("Broken horizon",CROSS,32,20,12)},
  {mv("Clock sweep",SWEEP,25,15,4.8),mv("Time lock",MARK,29,16,3.2),mv("Second hand",BEAM,27,15,13),mv("Temporal ring",DONUT,30,17,8),mv("Clockwork cross",CROSS,32,23,12)},
  {mv("Leviathan rush",DASH,28,17,13),mv("Primordial tide",WAVE,29,18,12),mv("Cosmic breath",BEAM,31,17,15),mv("Starfall",MARK,32,16,4),mv("Event horizon",DONUT,34,19,9),mv("Seven seas convergence",CROSS,35,25,15)}
 };
'''+s[j:]
    i=s.index(" static void update(FrontierBoss m)");j=s.index(" static void tick(PlayerTickEvent.Post",i)
    s=s[:i]+''' static void update(FrontierBoss m){
  ServerLevel w=(ServerLevel)m.level();UUID owner=owner(m);if(owner==null){m.fighting(false);return;}
  Run r=ACTIVE.computeIfAbsent(m.getUUID(),k->new Run(m,owner));
  if(m.tickCount%10==0){
   for(ServerPlayer p:w.players())if(p.distanceToSqr(m)<80*80)r.bar.addPlayer(p);else r.bar.removePlayer(p);
   r.bar.setProgress(m.getHealth()/m.getMaxHealth());r.bar.setName(Component.literal(Expansion.BOSSES[r.id]+"  |  Phase "+(r.phase+1)));
  }
  ServerPlayer target=null;double best=48*48;
  for(ServerPlayer p:w.players())if(p.isAlive()&&!p.isSpectator()){double d=m.distanceToSqr(p);if(d<best){best=d;target=p;}}
  if(target==null){m.fighting(false);m.motion(0);m.setDeltaMovement(Vec3.ZERO);r.windup=r.recovery=r.wave=r.echo=0;r.cooldown=25;return;}
  m.fighting(true);
  Vec3 from=m.position(),to=target.position(),dir=to.subtract(from);double dist=dir.horizontalDistance();
  float hp=m.getHealth()/m.getMaxHealth();int phase=r.id==7&&hp<.15f?3:hp<.35f?2:hp<.70f?1:0;
  if(phase>r.phase){
   r.phase=phase;m.stage(phase);r.transition=36;r.windup=r.recovery=r.wave=r.echo=0;r.cooldown=18;r.combo=0;m.motion(3);voice(w,m,3);
   say(target,Expansion.BOSSES[r.id]+" enters phase "+(phase+1)+"!");
  }
  if(r.transition>0){
   m.setDeltaMovement(Vec3.ZERO);m.animation(0,100*(36-r.transition)/36);
   if(r.transition%3==0){double rad=1+(36-r.transition)*.19;ring(w,m.position(),rad,particle(r.id),r.transition*.05);ring(w,m.position(),rad,ParticleTypes.END_ROD,1);}
   if(--r.transition==0)m.motion(0);return;
  }
  if(r.echo>0){if(r.echo%3==0)ring(w,r.echoAt,2.3,particle(r.id),.15);if(--r.echo==0){burst(w,r.echoAt,r.id,2.3);for(ServerPlayer p:w.players())if(canHit(p)&&Math.abs(p.getY()-r.echoAt.y)<2.4&&p.position().subtract(r.echoAt).horizontalDistance()<=2.3)hit(w,r,p,3+r.id*.65f);}}
  Move a=MOVES[r.id][r.attack];
  if(r.wave>0){
   double radius=(r.duration-r.wave+1)*a.radius()/r.duration;ring(w,r.waveAt,radius,particle(r.id),.18);ring(w,r.waveAt,radius,ParticleTypes.END_ROD,.4);
   for(ServerPlayer p:w.players())if(canHit(p)&&Math.abs(p.getY()-r.waveAt.y)<1.1&&Math.abs(p.position().subtract(r.waveAt).horizontalDistance()-radius)<.75&&r.waveHits.add(p.getUUID()))hit(w,r,p,damage(r));
   if(--r.wave==0){r.recovery=a.recovery();m.motion(4);}else m.animation(r.attack,100*(r.duration-r.wave)/r.duration);
   return;
  }
  if(r.recovery>0){
   if(a.kind()==DASH&&r.recovery>a.recovery()-r.duration){Vec3 previous=m.position();m.move(MoverType.SELF,r.facing.scale(a.radius()/r.duration));Vec3 next=m.position();
    for(ServerPlayer p:w.players())if(canHit(p)&&Math.abs(p.getY()-next.y)<2.2&&segment(p.position(),previous,next)<=m.getBbWidth()*.5+.7&&r.dashHits.add(p.getUUID()))hit(w,r,p,damage(r));
    if(r.recovery%2==0){w.sendParticles(particle(r.id),next.x,next.y+.6,next.z,12,.5,.5,.5,.08);m.animation(r.attack,100*(a.recovery()-r.recovery)/r.duration);}
   }else{m.motion(4);m.animation(r.attack,100*(a.recovery()-r.recovery)/Math.max(1,a.recovery()));}
   m.setDeltaMovement(Vec3.ZERO);
   if(--r.recovery==0){m.motion(0);r.cooldown=r.combo>0?8:Math.max(15,35-r.phase*5);if(r.combo>0)r.combo--;}
   return;
  }
  if(r.windup>0){
   m.setDeltaMovement(Vec3.ZERO);m.animation(r.attack,100*(r.duration-r.windup)/r.duration);
   if(r.windup%3==0||r.windup==1)telegraph(w,r,a);
   if(--r.windup==0){
    m.motion(2);m.animation(r.attack,0);voice(w,m,2);r.duration=a.kind()==DASH?Math.min(11,a.recovery()-3):18;
    if(a.kind()==DASH){r.dashHits.clear();r.recovery=a.recovery();}
    else if(a.kind()==WAVE){r.wave=r.duration;r.waveAt=r.origin;r.waveHits.clear();}
    else{strike(w,r,a);r.recovery=a.recovery();if(r.phase>=1&&(r.id==6||r.id==5||r.id==7)){r.echo=24;r.echoAt=r.aim;}}
   }return;
  }
  // Active pursuit and circling, with collision-respecting movement.
  face(m,dir);
  double speed=new double[]{.18,.24,.31,.22,.20,.29,.26,.27}[r.id]+r.phase*.035;
  Vec3 forward=horizontal(dir),side=new Vec3(-forward.z,0,forward.x);
  double desired=(r.id==5||r.id==6)?6.2:3.8;
  Vec3 movement=forward.scale(dist>desired?speed:dist<desired-1.6?-speed*.55:0).add(side.scale(speed*.5*Math.sin(m.tickCount*.075+r.id)));
  double dy=Math.max(-.16,Math.min(.16,to.y+(r.id==5?.7:.15)-from.y));m.move(MoverType.SELF,new Vec3(movement.x,dy,movement.z));m.setDeltaMovement(Vec3.ZERO);m.motion(5);m.animation(0,m.tickCount%100);
  if(r.cooldown>0){r.cooldown--;return;}if(dist>14||Math.abs(dir.y)>5)return;
  int choices=Math.min(MOVES[r.id].length,r.phase==0?2:r.phase==1?4:r.phase==2?5:6);
  int index=r.sequence++%choices;
  if(r.phase>=1&&m.getRandom().nextFloat()<.40f)index=m.getRandom().nextInt(choices);
  r.attack=index;a=MOVES[r.id][index];r.origin=m.position();r.aim=target.position();r.facing=horizontal(r.aim.subtract(r.origin));face(m,r.facing);
  r.duration=Math.max(22,a.windup()-r.phase*2);r.windup=r.duration;
  if(r.phase>=2&&r.combo==0&&m.getRandom().nextFloat()<.35f)r.combo=1;
  m.motion(1);m.animation(index,0);telegraph(w,r,a);voice(w,m,1);
  for(ServerPlayer p:w.players())if(p.distanceToSqr(m)<36*36)p.displayClientMessage(Component.literal(a.name()+"!"),true);
 }
 static boolean canHit(ServerPlayer p){return p.isAlive()&&!p.isSpectator()&&!p.isCreative();}
 static Vec3 horizontal(Vec3 v){Vec3 h=new Vec3(v.x,0,v.z);return h.lengthSqr()<.001?new Vec3(0,0,1):h.normalize();}
 static void face(FrontierBoss m,Vec3 v){float yaw=(float)(Math.atan2(-v.x,v.z)*180/Math.PI);m.setYRot(yaw);m.setYHeadRot(yaw);m.yBodyRot=yaw;}
 static float damage(Run r){return 4+r.id*.85f+r.phase*1.6f;}
 static void hit(ServerLevel w,Run r,ServerPlayer p,float damage){if(p.hurt(w.damageSources().mobAttack(r.mob),damage)){
  if(r.id==2||r.id==6)p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN,30,0));
  if(r.id==4)p.setRemainingFireTicks(40);
 }}
 static void voice(ServerLevel w,FrontierBoss m,int cue){w.playSound(null,m.blockPosition(),FrontierBoss.voice(m.variant(),cue),SoundSource.HOSTILE,1.15f,1f);}
 static SimpleParticleType particle(int id){return switch(id){case 0,3->ParticleTypes.BUBBLE_POP;case 1->ParticleTypes.SOUL_FIRE_FLAME;case 2->ParticleTypes.SNOWFLAKE;case 4->ParticleTypes.FLAME;case 5,7->ParticleTypes.REVERSE_PORTAL;default->ParticleTypes.ENCHANT;};}
 static void point(ServerLevel w,Vec3 p,SimpleParticleType type){w.sendParticles(type,p.x,p.y,p.z,1,0,0,0,0);}
 static void ring(ServerLevel w,Vec3 c,double radius,SimpleParticleType type,double y){int count=Math.max(16,Math.min(56,(int)(radius*7)));for(int i=0;i<count;i++){double a=i*Math.PI*2/count;point(w,c.add(Math.cos(a)*radius,y,Math.sin(a)*radius),type);}}
 static void rail(ServerLevel w,Vec3 a,Vec3 b,SimpleParticleType type){int count=Math.max(2,Math.min(40,(int)(a.distanceTo(b)*3)));for(int i=0;i<=count;i++)point(w,a.add(b.subtract(a).scale((double)i/count)),type);}
 static Vec3 turn(Vec3 v,double angle){return new Vec3(v.x*Math.cos(angle)-v.z*Math.sin(angle),0,v.z*Math.cos(angle)+v.x*Math.sin(angle));}
 static double segment(Vec3 p,Vec3 a,Vec3 b){Vec3 q=new Vec3(p.x,0,p.z),x=new Vec3(a.x,0,a.z),d=new Vec3(b.x-a.x,0,b.z-a.z);double l=d.lengthSqr();double t=l<.001?0:Math.max(0,Math.min(1,q.subtract(x).dot(d)/l));return q.distanceTo(x.add(d.scale(t)));}
 static void telegraph(ServerLevel w,Run r,Move a){
  Vec3 o=r.origin.add(0,.15,0),f=r.facing,s=new Vec3(-f.z,0,f.x);double radius=a.radius();SimpleParticleType type=ParticleTypes.END_ROD;
  switch(a.kind()){
   case SWEEP,FAN->{double angle=a.kind()==SWEEP?1.12:.60;for(int i=0;i<=24;i++)point(w,o.add(turn(f,-angle+2*angle*i/24).scale(radius)),type);rail(w,o,o.add(turn(f,-angle).scale(radius)),type);rail(w,o,o.add(turn(f,angle).scale(radius)),type);}
   case DASH,BEAM->{double width=a.kind()==DASH?r.mob.getBbWidth()*.5+.7:.95;for(int k:new int[]{-1,1}){Vec3 edge=o.add(s.scale(k*width));rail(w,edge,edge.add(f.scale(radius)),type);}}
   case MARK->ring(w,r.aim,radius,type,.15);
   case WAVE->ring(w,r.origin,1.2,type,.16);
   case DONUT->{ring(w,r.origin,radius,type,.16);ring(w,r.origin,2.4,type,.16);}
   case CROSS->{for(int k=0;k<4;k++){Vec3 v=turn(f,k*Math.PI/2),perp=turn(v,Math.PI/2);for(int sign:new int[]{-1,1}){Vec3 edge=o.add(perp.scale(sign*.85));rail(w,edge,edge.add(v.scale(radius)),type);}}}
  }
  if(r.windup%6==0)ring(w,r.origin,1.1,particle(r.id),.7);
 }
 static void burst(ServerLevel w,Vec3 pos,int id,double radius){w.sendParticles(particle(id),pos.x,pos.y+.4,pos.z,32,radius*.35,.7,radius*.35,.11);ring(w,pos,radius,particle(id),.15);}
 static void strike(ServerLevel w,Run r,Move a){
  Vec3 origin=r.origin,f=r.facing;double radius=a.radius();SimpleParticleType p=particle(r.id);
  switch(a.kind()){
   case SWEEP,FAN->{double angle=a.kind()==SWEEP?1.12:.60;for(int j=0;j<=12;j++){Vec3 v=turn(f,-angle+2*angle*j/12);rail(w,origin.add(0,.65,0),origin.add(v.scale(radius)).add(0,.65,0),p);}}
   case BEAM->{for(double y:new double[]{.3,.8,1.3})rail(w,origin.add(0,y,0),origin.add(f.scale(radius)).add(0,y,0),p);}
   case MARK->burst(w,r.aim,r.id,radius);
   case DONUT->{for(double x=2.4;x<=radius;x+=1.2)ring(w,origin,x,p,.25);}
   case CROSS->{for(int j=0;j<4;j++)rail(w,origin.add(0,.4,0),origin.add(turn(f,j*Math.PI/2).scale(radius)).add(0,.4,0),p);}
  }
  for(ServerPlayer player:w.players()){
   if(!canHit(player))continue;Vec3 at=player.position(),d=at.subtract(origin);double distance=d.horizontalDistance();
   if(Math.abs(at.y-(a.kind()==MARK?r.aim.y:origin.y))>2.6)continue;
   boolean impact=switch(a.kind()){
    case SWEEP,FAN->distance<=radius&&horizontal(d).dot(f)>=Math.cos(a.kind()==SWEEP?1.12:.60);
    case BEAM->segment(at,origin,origin.add(f.scale(radius)))<=.95;
    case MARK->at.subtract(r.aim).horizontalDistance()<=radius;
    case DONUT->distance>=2.4&&distance<=radius;
    case CROSS->segment(at,origin,origin.add(f.scale(radius)))<=.85||segment(at,origin,origin.add(f.scale(-radius)))<=.85||segment(at,origin,origin.add(turn(f,Math.PI/2).scale(radius)))<=.85||segment(at,origin,origin.add(turn(f,-Math.PI/2).scale(radius)))<=.85;
    default->false;
   };
   if(impact)hit(w,r,player,damage(r));
  }
 }
'''+s[j:]
    return s
edit("Bosses.java",combat)
def render(s):
    s=rep(s,'final List<String> glowing=new ArrayList<>();','final List<String> glowing=new ArrayList<>(); final java.util.Map<String,PartPose> rest=new java.util.HashMap<>(); final List<String> names=new ArrayList<>();')
    s=rep(s,'model=create(id);glow=model;','model=create(id);glow=model;for(String n:names)rest.put(n,model.getChild(n).storePose());')
    s=rep(s,'if(tile==3)glowing.add(name);','names.add(name);if(tile==3)glowing.add(name);')
    # Move jaw pivots to the actual mouth, and give front fins, tails and weapons
    # local pivots instead of rotating the entire model around the world origin.
    s=rep(s,'root.addOrReplaceChild(name,CubeListBuilder.create()', '''if(name.equals("jaw")||name.equals("beak")){px=x+w/2;py=y;pz=z+d;x-=px;y-=py;z-=pz;}
  if(name.equals("anchorShaft")||name.equals("anchorCross")||name.startsWith("anchorTip")){px=12;py=-15;pz=-4;x-=px;y-=py;z-=pz;}
  if(name.equals("scepter")||name.equals("scepterOrb")){px=16;py=-22;pz=-6;x-=px;y-=py;z-=pz;}
  root.addOrReplaceChild(name,CubeListBuilder.create()''')
    i=s.index("  float age=mob.tickCount");j=s.index("  pose.popPose();super.render",i)
    s=s[:i]+'''  for(String n:names)model.getChild(n).loadPose(rest.get(n));
  float age=mob.tickCount+partial;int motion=mob.motion(),phase=mob.stage(),attack=mob.attack();
  float t=Math.max(0,Math.min(1,(mob.frame()+partial*2)/100f));
  float smooth=t*t*(3-2*t),charge=motion==1?smooth:0,release=motion==2?1-t:0,relax=motion==4?1-smooth:0;
  float pulse=motion==3?(float)Math.sin(t*Math.PI):0;
  float intensity=motion==5?1:.45f;float swim=(float)Math.sin(age*(.20+phase*.035));
  float lean=charge*.26f-release*.35f-relax*.1f;
  for(String f:fins){ModelPart p=model.getChild(f);p.zRot=(swim*.28f*intensity+charge*.55f-release*.32f)*(f.endsWith("-1")?-1:1);p.yRot=charge*.2f;}
  for(int i=0;i<tails.size();i++){ModelPart p=model.getChild(tails.get(i));p.yRot=(float)Math.sin(age*.22-i*.75)*(.20f+phase*.06f)*intensity+(charge-release)*.12f;}
  for(String a:arms){ModelPart p=model.getChild(a);boolean left=a.endsWith("-1");float side=left?-1:1;p.xRot=(float)Math.sin(age*.17+(left?0:Math.PI))*.28f*intensity-charge*(attack%2==0?1.25f:.75f)+release*.85f;p.zRot=side*(charge*.45f+release*.38f+pulse*.45f);}
  if(model.hasChild("jaw"))model.getChild("jaw").xRot=-(charge*.48f+release*.62f+relax*.14f+.04f*swim);
  if(model.hasChild("head"))model.getChild("head").yRot=motion==5?swim*.035f:0;
  if(model.hasChild("lure"))model.getChild("lure").yRot=swim*.28f+charge*.3f;
  for(String n:names)if(n.startsWith("anchor")||n.startsWith("scepter"))model.getChild(n).xRot=-charge*1.1f+release*1.0f;
  if(id==6&&model.hasChild("handV")){model.getChild("handV").zRot=age*.08f+charge*2;model.getChild("handH").zRot=age*.04f+release*2;}
  pose.pushPose();double y=(id==1||id==3||id==4||id==6?.28:.72)+Math.sin(age*.12)*.08*intensity+pulse*.38-release*.1;
  pose.translate(0,y,0);pose.mulPose(Axis.YP.rotationDegrees(180-yaw));pose.mulPose(Axis.XP.rotationDegrees(lean*50));pose.mulPose(Axis.ZP.rotationDegrees(swim*intensity*3+(attack%2==0?1:-1)*charge*8));
  float shrink=mob.deathTime>0?Math.max(.05f,1-mob.deathTime/20f):1;pose.scale(-shrink,-shrink,shrink);
  model.render(pose,buffers.getBuffer(RenderType.entityCutoutNoCull(getTextureLocation(mob))),light,mob.hurtTime>0?OverlayTexture.pack(0,OverlayTexture.v(true)):OverlayTexture.NO_OVERLAY);
  var bright=buffers.getBuffer(RenderType.entityCutoutNoCull(getTextureLocation(mob)));
  for(String name:glowing)model.getChild(name).render(pose,bright,0xF000F0,OverlayTexture.NO_OVERLAY);
'''+s[j:]
    return s
edit("BossRenderer.java",render)
print("Added individual boss movesets, exact dodge telegraphs, active pursuit, combos and smooth synchronized combat poses.")
