package dev.fishingfrontier;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.world.BossEvent;
import net.minecraft.world.entity.*;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.minecraft.network.chat.Component;
import net.minecraft.core.particles.*;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import java.util.*;

public final class Bosses {
 static final Map<UUID,Run> ACTIVE=new HashMap<>();
 static final class Run {
  final FrontierBoss mob;final ServerBossEvent bar;final UUID owner;final int id;
  int cooldown=65,windup=0,attack=0,sequence=0,phase=0;Vec3 aim=Vec3.ZERO;
  Run(FrontierBoss m,UUID owner){this.mob=m;this.owner=owner;id=m.variant();bar=new ServerBossEvent(m.getDisplayName(),id==7?BossEvent.BossBarColor.PURPLE:id==4?BossEvent.BossBarColor.RED:BossEvent.BossBarColor.BLUE,BossEvent.BossBarOverlay.NOTCHED_10);}
 }
 static final String[][] MOVES={
  {"Tidal ring","Reef charge","Bubble burst"},
  {"Anchor swing","Phantom broadside","Deck rush"},
  {"Glacier bite","Ice fan","Frozen wake"},
  {"Royal whirlpool","Coral volley","Tidal judgment"},
  {"Magma slam","Ember barrage","Caldera ring"},
  {"Gravity well","Void beam","Astral blink"},
  {"Time lock","Clock sweep","Second strike"},
  {"Primordial tide","Cosmic beam","Starfall","Event horizon"}
 };
 static boolean summon(ServerPlayer p,int id){
  ServerLevel w=(ServerLevel)p.level();
  if(!p.isCreative()&&Profile.level(p)<Expansion.BOSS_LEVEL[id]){say(p,"Requires Fishing Level "+Expansion.BOSS_LEVEL[id]);return false;}
  if(id==7&&!p.isCreative()){for(int i=0;i<7;i++)if(Profile.get(p,"boss"+i)==0){say(p,"Defeat all seven minibosses first.");return false;}}
  String b=w.getBiome(p.blockPosition()).unwrapKey().map(k->k.location().getPath()).orElse("");
  boolean valid=switch(id){case 0->b.contains("river");case 1->b.contains("swamp");case 2->b.contains("frozen");case 3,7->b.contains("deep")&&b.contains("ocean");case 4->w.dimension().equals(Level.NETHER);case 5->w.dimension().equals(Level.END);case 6->Events.name(w).equals("Time Fracture");default->false;};
  if(!valid&&!p.isCreative()){say(p,"Wrong habitat for this relic.");return false;}
  if(ACTIVE.values().stream().anyMatch(r->r.mob.isAlive()&&r.owner.equals(p.getUUID()))){say(p,"You already have an active encounter.");return false;}
  FrontierBoss m=FrontierBoss.BOSSES.get(id).get().create(w);if(m==null)return false;
  Vec3 v=p.getLookAngle();m.moveTo(p.getX()+v.x*6,p.getY()+.5,p.getZ()+v.z*6,0,0);
  if(!w.noCollision(m)){m.moveTo(p.getX(),p.getY()+3,p.getZ(),0,0);if(!w.noCollision(m)){say(p,"Not enough space to summon.");return false;}}
  m.setCustomName(Component.literal(Expansion.BOSSES[id]));m.setCustomNameVisible(true);m.addTag("ff_owner_"+p.getUUID());m.setHealth(m.getMaxHealth());
  if(!w.addFreshEntity(m))return false;
  Run run=new Run(m,p.getUUID());ACTIVE.put(m.getUUID(),run);run.bar.addPlayer(p);
  say(p,Expansion.BOSSES[id]+" has awakened!");return true;
 }
 static void say(ServerPlayer p,String text){p.sendSystemMessage(Component.literal(text));}
 static UUID owner(FrontierBoss m){for(String t:m.getTags())if(t.startsWith("ff_owner_"))try{return UUID.fromString(t.substring(9));}catch(IllegalArgumentException ignored){}return null;}
 static void update(FrontierBoss m){
  ServerLevel w=(ServerLevel)m.level();UUID owner=owner(m);if(owner==null)return;
  Run r=ACTIVE.computeIfAbsent(m.getUUID(),k->new Run(m,owner));
  if(m.tickCount%10==0){
   for(ServerPlayer p:w.players())if(p.distanceToSqr(m)<80*80)r.bar.addPlayer(p);else r.bar.removePlayer(p);
   r.bar.setProgress(m.getHealth()/m.getMaxHealth());
  }
  ServerPlayer target=null;double best=48*48;
  for(ServerPlayer p:w.players())if(p.isAlive()&&!p.isSpectator()){double d=m.distanceToSqr(p);if(d<best){best=d;target=p;}}
  if(target==null){m.setDeltaMovement(Vec3.ZERO);return;}
  Vec3 from=m.position(),to=target.position(),dir=to.subtract(from);
  double dist=dir.horizontalDistance();
  float yaw=(float)(Math.atan2(-dir.x,dir.z)*180/Math.PI);m.setYRot(yaw);m.setYHeadRot(yaw);m.yBodyRot=yaw;
  int phase=m.getHealth()<m.getMaxHealth()*.3?2:m.getHealth()<m.getMaxHealth()*.65?1:0;
  if(phase!=r.phase){r.phase=phase;r.cooldown=Math.min(r.cooldown,30);w.sendParticles(ParticleTypes.ENCHANT,m.getX(),m.getY()+1,m.getZ(),45,1.3,1,1.3,.15);say(target,Expansion.BOSSES[r.id]+" enters phase "+(phase+1)+"!");}
  if(r.windup>0){m.setDeltaMovement(Vec3.ZERO);if(r.windup%4==0)telegraph(w,r);if(--r.windup==0){strike(w,r);r.cooldown=Math.max(28,85-r.id*3-r.phase*13);}return;}
  if(dist>5.5){Vec3 step=new Vec3(dir.x,0,dir.z).normalize().scale(.10+r.id*.009+r.phase*.018);double dy=Math.max(-.09,Math.min(.09,to.y+.45-from.y));m.move(MoverType.SELF,new Vec3(step.x,dy,step.z));}
  else if(Math.abs(to.y+.35-from.y)>.25)m.move(MoverType.SELF,new Vec3(0,Math.copySign(.045,to.y+.35-from.y),0));
  m.setDeltaMovement(Vec3.ZERO);
  if(--r.cooldown<=0){r.attack=r.sequence++%MOVES[r.id].length;r.aim=target.position().add(0,.15,0);r.windup=32-r.phase*5;telegraph(w,r);for(ServerPlayer p:w.players())if(p.distanceToSqr(m)<36*36)p.displayClientMessage(Component.literal(MOVES[r.id][r.attack]+"!"),true);w.playSound(null,m.blockPosition(),SoundEvents.AMETHYST_BLOCK_CHIME,SoundSource.HOSTILE,1f,.65f+r.id*.04f);}
 }
 static SimpleParticleType particle(int id){return switch(id){case 0,3->ParticleTypes.SPLASH;case 1->ParticleTypes.SOUL_FIRE_FLAME;case 2->ParticleTypes.SNOWFLAKE;case 4->ParticleTypes.FLAME;case 5,7->ParticleTypes.PORTAL;default->ParticleTypes.ENCHANT;};}
 static boolean line(Run r){return (r.id==5||r.id==7)&&r.attack==1||r.id==1&&r.attack==1||r.id==2&&r.attack==1;}
 static boolean aimed(Run r){return r.attack==2||r.id==5&&r.attack==0||r.id==7&&r.attack==3||r.id==6&&r.attack==0||r.id==3&&r.attack==1||r.id==4&&r.attack==1;}
 static double radius(Run r){return 3.2+r.id*.19+r.phase*.65;}
 static void telegraph(ServerLevel w,Run r){
  Vec3 a=r.mob.position().add(0,.25,0),b=r.aim;SimpleParticleType p=particle(r.id);
  if(line(r)){Vec3 d=b.subtract(a);for(int i=0;i<=24;i++){Vec3 v=a.add(d.scale(i/24d));w.sendParticles(p,v.x,v.y+.5,v.z,1,.04,.05,.04,0);}}
  else{Vec3 c=aimed(r)?b:a;double rad=radius(r);for(int i=0;i<24;i++){double ang=i*Math.PI/12;w.sendParticles(p,c.x+Math.cos(ang)*rad,c.y+.1,c.z+Math.sin(ang)*rad,1,.02,.02,.02,0);}}
 }
 static double segmentDistance(Vec3 p,Vec3 a,Vec3 b){Vec3 d=b.subtract(a);double l=d.lengthSqr();double t=l<.01?0:Math.max(0,Math.min(1,p.subtract(a).dot(d)/l));return p.distanceTo(a.add(d.scale(t)));}
 static void strike(ServerLevel w,Run r){
  FrontierBoss m=r.mob;Vec3 start=m.position(),aim=r.aim,center=aimed(r)?aim:start;double rad=radius(r);
  boolean rush=(r.id==0||r.id==2)&&r.attack==1||r.id==1&&r.attack==2||r.id==5&&r.attack==2;
  if(rush){Vec3 d=aim.subtract(start);double length=Math.min(5,d.length());if(length>.1)m.move(MoverType.SELF,d.normalize().scale(length));center=m.position();}
  if(r.id==5&&r.attack==2){Vec3 d=aim.subtract(start);if(d.length()>1)m.move(MoverType.SELF,d.normalize().scale(Math.min(3,d.length())));center=m.position();}
  w.sendParticles(particle(r.id),center.x,center.y+1,center.z,70,rad*.6,.8,rad*.6,.18);
  w.playSound(null,m.blockPosition(),SoundEvents.GENERIC_EXPLODE.value(),SoundSource.HOSTILE,.65f,.85f+r.id*.04f);
  for(ServerPlayer p:w.players()){
   if(!p.isAlive()||p.isSpectator()||p.isCreative())continue;
   boolean hit=line(r)?segmentDistance(p.position().add(0,.7,0),start,aim)<1.55+r.phase*.3:p.position().distanceTo(center)<rad+1;
   if(!hit)continue;
   float damage=4+r.id*1.25f+r.phase*2;
   p.hurt(w.damageSources().mobAttack(m),damage);
   Vec3 push=p.position().subtract(center);boolean pull=(r.id==3&&r.attack==0)||(r.id==5&&r.attack==0)||(r.id==7&&r.attack==3);
   double k=pull?-.7:.45;
   p.push(push.normalize().x*k,.19,push.normalize().z*k);p.hurtMarked=true;
   if(r.id==2||r.id==6)p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN,55,r.id==6?2:1));
   if(r.id==4)p.setRemainingFireTicks(60);
   if(r.id==5||r.id==7)p.addEffect(new MobEffectInstance(MobEffects.LEVITATION,18,0));
  }
 }
 static void tick(PlayerTickEvent.Post e){if(!(e.getEntity() instanceof ServerPlayer p)||p.tickCount%20!=0)return;Iterator<Run> i=ACTIVE.values().iterator();while(i.hasNext()){Run r=i.next();if(!r.mob.isAlive()||r.mob.isRemoved()){r.bar.removeAllPlayers();i.remove();}else if(r.mob.level()!=p.level()||r.mob.distanceToSqr(p)>80*80)r.bar.removePlayer(p);}}
 static void death(LivingDeathEvent e){if(!(e.getEntity() instanceof FrontierBoss m)||!(m.level() instanceof ServerLevel w))return;int id=m.variant();Run r=ACTIVE.remove(m.getUUID());if(r!=null)r.bar.removeAllPlayers();ServerPlayer killer=e.getSource().getEntity() instanceof ServerPlayer p?p:null;if(killer==null)return;UUID owner=owner(m);
  for(ServerPlayer p:w.players()){if(p.distanceToSqr(m)>32*32)continue;if(p!=killer&&!p.getUUID().equals(owner))continue;Profile.set(p,"boss"+id,Profile.get(p,"boss"+id)+1);Profile.give(p,Expansion.DROPS[id],1+(Profile.perk(p,2)>=10?1:0));if(id==7){Profile.give(p,"leviathan_scale",1);Profile.give(p,"leviathan_trophy",1);}Profile.coins(p,1000*(id+1));Profile.xp(p,500*(id+1));say(p,"Victory: "+Expansion.BOSSES[id]+"!");}
 }
}
