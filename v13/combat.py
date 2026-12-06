from pathlib import Path
import re
B=Path("FrontierBosses-source/src/main/java/dev/frontierbosses")
p=B/"Expansion.java";s=p.read_text()
s,n=re.subn(r'BOSS_HP=\{[^}]+\}',"BOSS_HP={120,165,220,310,390,480,570,780}",s,count=1);assert n==1;p.write_text(s)
p=B/"FrontierBoss.java";s=p.read_text()
s,n=re.subn(r'\.add\(Attributes.ATTACK_DAMAGE,new int\[\]\{[^}]+\}\[i\]\)',".add(Attributes.ATTACK_DAMAGE,new int[]{12,14,17,20,23,26,29,34}[i])",s,count=1);assert n==1
s=s.replace(".add(Attributes.MOVEMENT_SPEED,.24)",".add(Attributes.MOVEMENT_SPEED,.40)")
p.write_text(s)
p=B/"Bosses.java";s=p.read_text()
def rep(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b,1)
rep("int cooldown=65","int cooldown=16")
rep("Vec3 pressureAt=Vec3.ZERO;","Vec3 pressureAt=Vec3.ZERO; Vec3 direction3=new Vec3(0,0,1); int stuck=0;")
rep("return new float[]{9,11,13,15,17,19,21,24}[r.id]+r.phase*2.5f;","return new float[]{12,14,17,20,23,26,29,34}[r.id]+r.phase*3.5f;")
# Persisted old mobs may have saved base health; upgrade once and keep HP percentage.
rep("  Run r=ACTIVE.computeIfAbsent(m.getUUID(),k->new Run(m,owner));","""  Run r=ACTIVE.computeIfAbsent(m.getUUID(),k->new Run(m,owner));
  if(m.getMaxHealth()!=Expansion.BOSS_HP[r.id]){
   float fraction=m.getHealth()/Math.max(1,m.getMaxHealth());
   var hpAttribute=m.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH);
   if(hpAttribute!=null&&hpAttribute.getBaseValue()!=Expansion.BOSS_HP[r.id]){
    hpAttribute.setBaseValue(Expansion.BOSS_HP[r.id]);m.setHealth(Math.max(1,m.getMaxHealth()*fraction));
   }
  }""")
rep("p.blockPosition().distSqr(m.arenaHome())<(r.id==7?40*40:30*30)","withinArena(r,p.position(),false)")
rep("m.blockPosition().distSqr(m.arenaHome())>(r.id==7?32*32:23*23)","!withinArena(r,m.position(),true)")
rep("r.cooldown=25;","r.cooldown=14;")
rep("r.transition=36;","r.transition=28;")
rep("100*(36-r.transition)/36","100*(28-r.transition)/28")
rep("(36-r.transition)*.19","(28-r.transition)*.22")
rep("r.cooldown=5;}else r.cooldown=Math.max(9,24-r.phase*5);","r.cooldown=3;}else r.cooldown=Math.max(4,13-r.phase*3);")
rep("double speed=new double[]{.23,.29,.34,.27,.25,.34,.31,.32}[r.id]+r.phase*.045;","double speed=new double[]{.34,.40,.45,.48,.36,.46,.42,.49}[r.id]+r.phase*.055;")
rep("double desired=(r.id==5||r.id==6)?6.2:3.8;","double desired=(r.id==5||r.id==6)?4.5:2.6;")
rep("double dy=Math.max(-.16,Math.min(.16,to.y+(r.id==5?.7:.15)-from.y));m.move(MoverType.SELF,new Vec3(movement.x,dy,movement.z));m.setDeltaMovement(Vec3.ZERO);","""double dy=Math.max(-.32,Math.min(.32,to.y-from.y));
  Vec3 step=new Vec3(movement.x,dy,movement.z);
  if(aquatic(r)){
   // Pursue the player's actual three-dimensional hitbox, not the water floor.
   Vec3 delta=target.getBoundingBox().getCenter().subtract(m.getBoundingBox().getCenter());
   double distance=delta.length();
   step=distance>desired?delta.normalize().scale(Math.min(speed,distance-desired+.12)):Vec3.ZERO;
   if(distance<desired+1)step=step.add(side.scale(speed*.18*Math.sin(m.tickCount*.10+r.id)));
  }
  Vec3 before=m.position();m.move(MoverType.SELF,step);
  if(step.lengthSqr()>.015&&m.position().distanceToSqr(before)<.0025)r.stuck++;else r.stuck=0;
  if(r.stuck>=6){m.move(MoverType.SELF,new Vec3(0,aquatic(r)?(dir.y>=0?.38:-.38):.32,0));r.stuck=0;}
  m.setDeltaMovement(Vec3.ZERO);""")
rep("if(r.pressure>0||dist>16||Math.abs(dir.y)>5)return;","if(r.pressure>0||dist>18||Math.abs(dir.y)>(aquatic(r)?18:5))return;")
# Every boss gets a close-range attack choice; the king gains a new charge.
rep('mv("Royal sweep",SWEEP,24,14,4.8),mv("Coral volley",FAN,29,17,12),mv("Royal whirlpool",DONUT,30,17,7)', 'mv("Royal sweep",SWEEP,24,14,4.8),mv("Royal pursuit",DASH,20,18,12),mv("Coral volley",FAN,29,17,12),mv("Royal whirlpool",DONUT,30,17,7)')
# Shorten recovery and windup for all patterns, while retaining a readable warning.
s,n=re.subn(r'mv\(("[^"]+"),([A-Z]+),(\d+),(\d+),([0-9.]+)\)',lambda m:'mv('+m[1]+','+m[2]+','+str(max(15,round(int(m[3])*.78)))+','+str(max(13 if m[2]=="DASH" else 8,round(int(m[4])*.78)))+','+m[5]+')',s);assert n>=49,n
rep("r.duration=Math.max(20,a.windup()-r.phase*2);","r.duration=Math.max(14,a.windup()-r.phase);")
rep("r.attack=index;a=MOVES[r.id][index];r.origin=m.position();r.aim=target.position();r.facing=horizontal(r.aim.subtract(r.origin));face(m,r.facing);","""  // At close range prioritize a strike, rather than choosing an attack that
  // intentionally has an empty center. Underwater, alternate sweeps and lunges.
  if(m.distanceToSqr(target)<25){
   for(int k=0;k<choices;k++)if(MOVES[r.id][k].kind()==SWEEP&&r.lastAttack!=k){index=k;break;}
  }
  if(aquatic(r)&&Math.abs(dir.y)>3){
   for(int k=0;k<choices;k++)if(MOVES[r.id][k].kind()==DASH||MOVES[r.id][k].kind()==MARK){index=k;break;}
  }
  r.attack=index;r.lastAttack=index;a=MOVES[r.id][index];r.origin=m.position();r.aim=target.position();
  r.direction3=target.getBoundingBox().getCenter().subtract(m.getBoundingBox().getCenter()).normalize();
  if(r.direction3.lengthSqr()<.001)r.direction3=new Vec3(0,0,1);
  r.facing=horizontal(r.aim.subtract(r.origin));face(m,r.facing);""")
# 3D dash sweeps across the actual player's hitbox along the collision-resolved path.
rep("m.move(MoverType.SELF,r.facing.scale(a.radius()/r.duration));","m.move(MoverType.SELF,(aquatic(r)?r.direction3:r.facing).scale(a.radius()/r.duration));")
rep("Math.abs(p.getY()-next.y)<2.2&&segment(p.position(),previous,next)<=m.getBbWidth()*.5+.7","dashContact(r,p,previous,next)")
rep("Math.abs(p.getY()-r.waveAt.y)<1.1&&Math.abs(p.position().subtract(r.waveAt).horizontalDistance()-radius)<.75","waveContact(r,p,r.waveAt,radius)")
rep("Math.abs(p.getY()-r.pressureAt.y)<2.2&&p.position().subtract(r.pressureAt).horizontalDistance()<=2.5","markedContact(r,p,r.pressureAt,2.5)")
rep("Math.abs(p.getY()-r.echoAt.y)<2.4&&p.position().subtract(r.echoAt).horizontalDistance()<=2.3","markedContact(r,p,r.echoAt,2.3)")
# Keep all damage subject to normal survival and line-of-sight conditions.
rep("if(p.hurt(w.damageSources().mobAttack(r.mob),damage))","if(canHit(p)&&r.mob.hasLineOfSight(p)&&p.hurt(w.damageSources().mobAttack(r.mob),damage))")
rep(" static boolean canHit(ServerPlayer p)", """ static boolean aquatic(Run r){return r.id==0||r.id==2||r.id==3||r.id==7||r.mob.isInWater();}
 static boolean withinArena(Run r,Vec3 p,boolean boss){
  Vec3 h=Vec3.atBottomCenterOf(r.mob.arenaHome());double radius=boss?(r.id==7?34:27):(r.id==7?44:36);
  Vec3 d=p.subtract(h);return d.horizontalDistanceSqr()<radius*radius&&Math.abs(d.y)<(aquatic(r)?32:18);
 }
 static double segment3(Vec3 p,Vec3 a,Vec3 b){
  Vec3 d=b.subtract(a);double l=d.lengthSqr();
  double t=l<.0001?0:Math.max(0,Math.min(1,p.subtract(a).dot(d)/l));
  return p.distanceTo(a.add(d.scale(t)));
 }
 static boolean dashContact(Run r,ServerPlayer p,Vec3 from,Vec3 to){
  if(!aquatic(r))return Math.abs(p.getY()-to.y)<3&&segment(p.position(),from,to)<=r.mob.getBbWidth()*.5+.95;
  double h=r.mob.getBbHeight()*.5;
  return segment3(p.getBoundingBox().getCenter(),from.add(0,h,0),to.add(0,h,0))<=r.mob.getBbWidth()*.5+.9;
 }
 static boolean markedContact(Run r,ServerPlayer p,Vec3 center,double radius){
  Vec3 d=p.position().subtract(center);
  return aquatic(r)?d.lengthSqr()<=radius*radius:Math.abs(d.y)<3.0&&d.horizontalDistance()<=radius;
 }
 static boolean waveContact(Run r,ServerPlayer p,Vec3 center,double radius){
  Vec3 d=p.position().subtract(center);
  return aquatic(r)?Math.abs(d.length()-radius)<=1.05:Math.abs(d.y)<2.0&&Math.abs(d.horizontalDistance()-radius)<=1.05;
 }
 static void sphere(ServerLevel w,Vec3 c,double radius,SimpleParticleType type){
  ring(w,c,radius,type,0);
  for(int axis=0;axis<2;axis++)for(int k=0;k<24;k++){
   double a=k*Math.PI/12;Vec3 v=axis==0?new Vec3(Math.cos(a)*radius,Math.sin(a)*radius,0):new Vec3(0,Math.sin(a)*radius,Math.cos(a)*radius);
   point(w,c.add(v),type);
  }
 }
 static boolean canHit(ServerPlayer p)""")
# Matching 3D warnings for lunge, beam and targeted attacks.
rep("  switch(a.kind()){\n   case SWEEP,FAN->{double angle=a.kind()==SWEEP?1.12:.60;","""  if(aquatic(r)){
   Vec3 center=r.origin.add(0,r.mob.getBbHeight()*.5,0);
   if(a.kind()==DASH||a.kind()==BEAM){
    Vec3 end=center.add(r.direction3.scale(radius));rail(w,center,end,type);
    for(double f0:new double[]{.25,.5,.75,1})sphere(w,center.add(r.direction3.scale(radius*f0)),a.kind()==DASH?r.mob.getBbWidth()*.5+.9:1.35,type);
    return;
   }
   if(a.kind()==MARK){sphere(w,r.aim,radius,type);return;}
   if(a.kind()==WAVE){sphere(w,r.origin,1.2,type);return;}
   if(a.kind()==DONUT){sphere(w,r.origin,radius,type);sphere(w,r.origin,1.8,type);return;}
   if(a.kind()==SWEEP||a.kind()==FAN){
    sphere(w,center,Math.min(radius,5.5),type);rail(w,center,center.add(r.direction3.scale(radius)),particle(r.id));return;
   }
  }
  switch(a.kind()){
   case SWEEP,FAN->{double angle=a.kind()==SWEEP?1.12:.60;""")
rep("ring(w,r.waveAt,radius,particle(r.id),.18);ring(w,r.waveAt,radius,ParticleTypes.END_ROD,.4);","if(aquatic(r))sphere(w,r.waveAt,radius,particle(r.id));else{ring(w,r.waveAt,radius,particle(r.id),.18);ring(w,r.waveAt,radius,ParticleTypes.END_ROD,.4);}")
rep("   if(Math.abs(at.y-((a.kind()==MARK||a.kind()==PILLARS)?r.aim.y:origin.y))>2.6)continue;","""   boolean water=aquatic(r);
   if(!water&&Math.abs(at.y-((a.kind()==MARK||a.kind()==PILLARS)?r.aim.y:origin.y))>3.1)continue;
   if(water&&(a.kind()==PILLARS||a.kind()==CROSS||a.kind()==SPIRAL)&&Math.abs(at.y-(a.kind()==PILLARS?r.aim.y:origin.y))>4)continue;""")
rep("case SWEEP,FAN->distance<=radius&&horizontal(d).dot(f)>=Math.cos(a.kind()==SWEEP?1.12:.60);","""case SWEEP,FAN->water?(
     player.getBoundingBox().getCenter().distanceTo(r.mob.getBoundingBox().getCenter())<=Math.min(radius,5.5)+.4||
     player.getBoundingBox().getCenter().distanceTo(r.mob.getBoundingBox().getCenter())<=radius&&player.getBoundingBox().getCenter().subtract(r.mob.getBoundingBox().getCenter()).normalize().dot(r.direction3)>=Math.cos(a.kind()==SWEEP?1.12:.60)
    ):distance<=radius&&(horizontal(d).dot(f)>=Math.cos(a.kind()==SWEEP?1.12:.60)||a.kind()==SWEEP&&player.getBoundingBox().intersects(r.mob.getBoundingBox().inflate(1.0,1.1,1.0)));""")
rep("case BEAM->segment(at,origin,origin.add(f.scale(radius)))<=.95;","case BEAM->water?segment3(player.getBoundingBox().getCenter(),r.mob.getBoundingBox().getCenter(),r.mob.getBoundingBox().getCenter().add(r.direction3.scale(radius)))<=1.35:segment(at,origin,origin.add(f.scale(radius)))<=1.25;")
rep("case MARK->at.subtract(r.aim).horizontalDistance()<=radius;","case MARK->markedContact(r,player,r.aim,radius);")
rep("case DONUT->distance>=2.4&&distance<=radius;","case DONUT->water?d.length()>=1.8&&d.length()<=radius:distance>=2.0&&distance<=radius;")
# Match the 3D beam visual to the hit path.
rep("case BEAM->{for(double y:new double[]{.3,.8,1.3})rail(w,origin.add(0,y,0),origin.add(f.scale(radius)).add(0,y,0),p);}","case BEAM->{if(aquatic(r)){Vec3 c=r.mob.getBoundingBox().getCenter();rail(w,c,c.add(r.direction3.scale(radius)),p);}else for(double y:new double[]{.3,.8,1.3})rail(w,origin.add(0,y,0),origin.add(f.scale(radius)).add(0,y,0),p);}")
p.write_text(s)
# Exercise the exact 3D segment helper on server startup in the existing smoke test.
p=B/"WorldgenSmoke.java";s=p.read_text();needle="  if(job==null){"
assert needle in s
s=s.replace(needle,needle+"""
   var a=new net.minecraft.world.phys.Vec3(0,0,0);
   var b=new net.minecraft.world.phys.Vec3(0,8,0);
   if(Bosses.segment3(new net.minecraft.world.phys.Vec3(0,4,0),a,b)>.001||
      Math.abs(Bosses.segment3(new net.minecraft.world.phys.Vec3(3,4,0),a,b)-3)>.001||
      Math.abs(Bosses.segment3(new net.minecraft.world.phys.Vec3(0,12,0),a,b)-4)>.001){
    fail(server,"3D collision geometry self-test failed");return;
   }
   System.out.println("FRONTIER_COMBAT_GEOMETRY_PASS");
""",1);p.write_text(s)
print("Buffed all eight bosses, added vertical pursuit, 3D charges and water-depth collision geometry.")
