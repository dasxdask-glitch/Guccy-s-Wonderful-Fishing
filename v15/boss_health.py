from pathlib import Path
import re
B=Path("FrontierBosses-source")
J=B/"src/main/java/dev/frontierbosses"
def rep(s,a,b):
 assert a in s,a
 return s.replace(a,b,1)
p=J/"Expansion.java";s=p.read_text()
s=rep(s,"BOSS_HP={120,165,220,310,390,480,570,780}","BOSS_HP={240,330,440,620,780,960,1140,1560}")
p.write_text(s)
# Vanilla max-health attribute is capped at 1024. The excess is a persistent
# absorption reserve, included in all phase and boss-bar calculations.
p=J/"FrontierBoss.java";s=p.read_text()
s=rep(s,".add(Attributes.MAX_HEALTH,Math.min(1000,Expansion.BOSS_HP[i]))",".add(Attributes.MAX_HEALTH,Math.min(1024,Expansion.BOSS_HP[i]))\n            .add(Attributes.MAX_ABSORPTION,Math.max(0,Expansion.BOSS_HP[i]-1024))")
p.write_text(s)
p=J/"Bosses.java";s=p.read_text()
start=s.index("  if(m.getMaxHealth()!=Expansion.BOSS_HP[r.id]){")
end=s.index("\n  }",start)+len("\n  }")
s=s[:start]+"  initializeHealth(m);"+s[end:]
s=rep(s,"r.bar.setProgress(m.getHealth()/m.getMaxHealth());","r.bar.setProgress(healthFraction(m));")
s=rep(s,"float hp=m.getHealth()/m.getMaxHealth();","float hp=healthFraction(m);")
s=rep(s,"int stuck=0;","int stuck=0; final Map<UUID,Long> contactCooldown=new HashMap<>();")
s=rep(s,"  m.fighting(true);","  m.fighting(true);\n  contactDamage(w,r);")
s=rep(s," static boolean aquatic(Run r)",''' static void initializeHealth(FrontierBoss m){
  if(m.getTags().contains("ff_health_v2"))return;
  int total=Expansion.BOSS_HP[m.variant()];
  float fraction=Math.max(0,Math.min(1,m.getHealth()/Math.max(1,m.getMaxHealth())));
  var hp=m.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH);
  var absorption=m.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_ABSORPTION);
  if(hp==null||absorption==null)throw new IllegalStateException("Boss health attributes unavailable");
  hp.setBaseValue(Math.min(1024,total));
  absorption.setBaseValue(Math.max(0,total-1024));
  float remaining=total*fraction;
  m.setHealth(Math.max(1,Math.min(m.getMaxHealth(),remaining)));
  m.setAbsorptionAmount(Math.max(0,remaining-m.getMaxHealth()));
  m.addTag("ff_health_v2");
 }
 static float healthFraction(FrontierBoss m){
  return Math.max(0,Math.min(1,(m.getHealth()+m.getAbsorptionAmount())/Expansion.BOSS_HP[m.variant()]));
 }
 static final float[] CONTACT={4,5,6,7,8,9,10,12};
 static boolean touching(net.minecraft.world.phys.AABB a,net.minecraft.world.phys.AABB b){
  return a.inflate(.15).intersects(b);
 }
 static void contactDamage(ServerLevel w,Run r){
  // Actual three-dimensional body contact, including underwater.
  // Normal Minecraft armor, shields and invulnerability frames still apply.
  long now=w.getGameTime();
  if(now%200==0)r.contactCooldown.entrySet().removeIf(e->e.getValue()<=now);
  for(ServerPlayer p:w.players()){
   if(!canHit(p)||!withinArena(r,p.position(),false)||!touching(r.mob.getBoundingBox(),p.getBoundingBox()))continue;
   if(!r.mob.hasLineOfSight(p)||r.contactCooldown.getOrDefault(p.getUUID(),0L)>now)continue;
   r.contactCooldown.put(p.getUUID(),now+20);
   p.hurt(w.damageSources().mobAttack(r.mob),CONTACT[r.id]+r.phase);
  }
 }
 static boolean aquatic(Run r)''')
p.write_text(s)
# Check all boss health totals (including the >1024 HP reserve) on an actual
# server, and check contact geometry both vertically and horizontally.
p=J/"WorldgenSmoke.java";s=p.read_text()
s=rep(s,'   System.out.println("FRONTIER_COMBAT_GEOMETRY_PASS");','''   System.out.println("FRONTIER_COMBAT_GEOMETRY_PASS");
   for(int i=0;i<FrontierBoss.BOSSES.size();i++){
    FrontierBoss mob=FrontierBoss.BOSSES.get(i).get().create(w);
    if(mob==null){fail(server,"Boss creation failed: "+i);return;}
    mob.setHealth(mob.getMaxHealth());Bosses.initializeHealth(mob);
    float total=mob.getHealth()+mob.getAbsorptionAmount();
    if(Math.abs(total-Expansion.BOSS_HP[i])>.01f||Math.abs(Bosses.healthFraction(mob)-1)>.001f){
     fail(server,"Wrong effective health for boss "+i+": "+total);return;
    }
    mob.discard();
   }
   var box=new net.minecraft.world.phys.AABB(0,0,0,2,2,2);
   if(!Bosses.touching(box,new net.minecraft.world.phys.AABB(1,1,1,3,3,3))||
      Bosses.touching(box,new net.minecraft.world.phys.AABB(1,4,1,3,6,3))){
    fail(server,"Contact hitbox geometry failed");return;
   }
   System.out.println("FRONTIER_HEALTH_CONTACT_PASS");''')
p.write_text(s)
p=B/"build.gradle";p.write_text(rep(p.read_text(),"version = '1.1.1'","version = '1.1.2'"))
p=B/"src/main/resources/META-INF/neoforge.mods.toml";p.write_text(rep(p.read_text(),'version="1.1.1"','version="1.1.2"'))
print("Doubled all boss health, persistent overflow reserve and cooldown-limited contact damage.")
