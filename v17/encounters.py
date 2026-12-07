from pathlib import Path
import re
B=Path("FrontierBosses-source");J=B/"src/main/java/dev/frontierbosses"
def rep(s,a,b):
 assert a in s,a
 return s.replace(a,b,1)
p=J/"Expansion.java";s=p.read_text()
s=rep(s,"BOSS_HP={240,330,440,620,780,960,1140,1560}","BOSS_HP={360,495,660,930,1170,1440,1710,2340}")
p.write_text(s)
p=J/"Bosses.java";s=p.read_text()
# Upgrade already-spawned bosses proportionally, including their old health reserve.
s=rep(s,'if(m.getTags().contains("ff_health_v2"))return;', 'if(m.getTags().contains("ff_health_v3"))return;')
s=rep(s,'float fraction=Math.max(0,Math.min(1,m.getHealth()/Math.max(1,m.getMaxHealth())));','float oldTotal=m.getTags().contains("ff_health_v2")?new int[]{240,330,440,620,780,960,1140,1560}[m.variant()]:m.getMaxHealth();\n  float fraction=Math.max(0,Math.min(1,(m.getHealth()+m.getAbsorptionAmount())/Math.max(1,oldTotal)));')
s=rep(s,'m.addTag("ff_health_v2");','m.addTag("ff_health_v3");')
# Add four patterns per boss, using the previously verified geometry and animation types.
add=[
[("Reef shatter","CROSS",36,22,17),("Rising tide","BEAM",35,22,22),("Whirling current","SPIRAL",40,24,16),("Deepwater springs","PILLARS",42,25,3.8)],
[("Cannonade","PILLARS",36,24,3.5),("Spectral wake","WAVE",36,25,18),("Ghostly anchor","BEAM",38,22,24),("Deadman's spiral","SPIRAL",43,26,19)],
[("Glacial crash","SWEEP",34,22,7),("Avalanche wave","WAVE",38,24,20),("Ice prison","PILLARS",42,26,3.5),("Whiteout cross","CROSS",42,24,21)],
[("Abyssal lance","BEAM",36,23,26),("Tsunami","WAVE",40,25,22),("Deep sea cross","CROSS",40,24,21),("Ocean's fury","SPIRAL",44,27,22)],
[("Magma rush","DASH",34,24,19),("Infernal circle","DONUT",40,24,12),("Ashfall","MARK",36,21,5),("Volcano spiral","SPIRAL",44,27,22)],
[("Null surge","WAVE",38,24,22),("Rift barrage","FAN",38,22,26),("Gravity fracture","PILLARS",44,26,4),("Abyssal eclipse","MARK",42,24,5)],
[("Accelerated charge","DASH",34,23,20),("Clock pulse","WAVE",38,24,22),("Shattered seconds","SPIRAL",44,26,22),("Temporal barrage","FAN",40,24,26)],
[("Cosmic spear","FAN",38,22,30),("Astral eruption","PILLARS",44,27,5),("Worldbreaker","SWEEP",38,24,9),("Endless orbit","DONUT",44,27,15)]]
i=s.index(" static final Move[][] MOVES={");j=s.index("\n };",i)
table=s[i:j];lines=table.splitlines()
rows=[k for k,l in enumerate(lines) if l.strip().startswith("{mv(")]
assert len(rows)==8,rows
for k,extras in zip(rows,add):
 l=lines[k];idx=l.rfind("}")
 suffix="".join(',mv("%s",%s,%d,%d,%s)'%t for t in extras)
 lines[k]=l[:idx]+suffix+l[idx:]
s=s[:i]+"\n".join(lines)+s[j:]
# Phase 1 retains the dodgeable timings from the prior release.
# Later phases shorten windups/recovery, while the actual attack geometry
# uses the same range for warnings and damage checks.
s=rep(s,"Move a=MOVES[r.id][r.attack];","Move a=phaseMove(r,MOVES[r.id][r.attack]);")
s=rep(s,"a=MOVES[r.id][index];","a=phaseMove(r,MOVES[r.id][index]);")
s=rep(s,"r.phase==0?3:r.phase==1?4:r.phase==2?MOVES[r.id].length-(r.id==7?2:0):MOVES[r.id].length","r.phase==0?5:r.phase==1?8:r.phase==2?MOVES[r.id].length-(r.id==7?2:0):MOVES[r.id].length")
s=rep(s,"r.duration=Math.max(26,a.windup()-r.phase);","r.duration=Math.max(r.phase==0?26:r.phase==1?22:18,a.windup());")
s=rep(s,"r.cooldown=12;}else r.cooldown=Math.max(14,26-r.phase*4);","r.cooldown=Math.max(5,12-r.phase*2);}else r.cooldown=Math.max(8,28-r.phase*6);")
s=rep(s,"return new float[]{12,14,17,20,23,26,29,34}[r.id]+r.phase*3.5f;","return new float[]{12,14,17,20,23,26,29,34}[r.id]*new float[]{1f,1.25f,1.55f,1.85f}[r.phase];")
s=rep(s,"double best=48*48;","double best=68*68;")
s=rep(s,"r.id==7?34:27","r.id==7?48:38")
s=rep(s,"r.id==7?44:36","r.id==7?60:50")
s=rep(s,"(aquatic(r)?32:18)","(aquatic(r)?44:24)")
s=rep(s,"r.pressure>0||dist>18||Math.abs(dir.y)>(aquatic(r)?18:5)","r.pressure>0||dist>30||Math.abs(dir.y)>(aquatic(r)?30:7)")
s=rep(s,"+.055","+.055") if "+.055" in s else s
s=rep(s,"+r.phase*.055","+r.phase*.085")
s=rep(s,"CONTACT[r.id]+r.phase","CONTACT[r.id]+r.phase*2")
# Long-range attacks are preferred when a player is beyond ordinary melee range.
anchor="  r.attack=index;r.lastAttack=index;"
s=rep(s,anchor,'''  if(dist>12){
   int bestIndex=-1;double bestRadius=0;
   for(int k=0;k<choices;k++){
    Move option=phaseMove(r,MOVES[r.id][k]);
    if(k==r.lastAttack)continue;
    if(option.kind()==MARK||option.kind()==PILLARS){bestIndex=k;break;}
    if((option.kind()==BEAM||option.kind()==DASH||option.kind()==FAN||option.kind()==WAVE)&&option.radius()>bestRadius){bestIndex=k;bestRadius=option.radius();}
   }
   if(bestIndex>=0)index=bestIndex;
  }
'''+anchor)
s=rep(s," static boolean aquatic(Run r)",''' static Move phaseMove(Run r,Move a){
  double speed=new double[]{1,.82,.68,.60}[r.phase];
  double radius=a.radius();
  switch(a.kind()){
   case DASH,FAN,BEAM,WAVE,CROSS,SPIRAL->radius*=1.28+r.phase*.08;
   case SWEEP,DONUT->radius*=1.10+r.phase*.04;
   default->radius*=1+r.phase*.05;
  }
  return new Move(a.name(),a.kind(),Math.max(18,(int)Math.round(a.windup()*speed)),
    Math.max(a.kind()==DASH?16:12,(int)Math.round(a.recovery()*speed)),radius);
 }
 static boolean aquatic(Run r)''')
# Keep telegraphs and impacts at reasonable density, not massive phase bursts.
s=s.replace("Math.min(56,(int)(radius*7))","Math.min(40,(int)(radius*5))")
s=s.replace("Math.min(40,(int)(a.distanceTo(b)*3))","Math.min(32,(int)(a.distanceTo(b)*2))")
# Remove the direct drop path entirely. Arena victory records are authoritative.
i=s.index(" static void death(LivingDeathEvent e)")
s=s[:i]+''' static void death(LivingDeathEvent e){
  if(!(e.getEntity() instanceof FrontierBoss m)||!(m.level() instanceof ServerLevel w))return;
  Run r=ACTIVE.remove(m.getUUID());if(r!=null)r.bar.removeAllPlayers();
  if(!m.getTags().contains("ff_arena"))return;
  if(VictoryLoot.defeat(w,m)){
   for(ServerPlayer p:w.players())if(p.distanceToSqr(m)<80*80)say(p,"Victory: "+Expansion.BOSSES[m.variant()]+"! Claim the chest at the arena center.");
  }
 }
}
'''
p.write_text(s)
# Store the exact ritual altar, even if a large boss spawns higher to avoid collision.
p=J/"FrontierBoss.java";s=p.read_text()
s=rep(s,"private net.minecraft.core.BlockPos arenaHome;","private net.minecraft.core.BlockPos arenaHome;\n    private net.minecraft.core.BlockPos ritualAltar;\n    net.minecraft.core.BlockPos ritualAltar(){return ritualAltar;}\n    void setRitualAltar(net.minecraft.core.BlockPos p){ritualAltar=p.immutable();}")
s=rep(s,'if(arenaHome!=null)n.putLong("ArenaHome",arenaHome.asLong());','if(arenaHome!=null)n.putLong("ArenaHome",arenaHome.asLong());if(ritualAltar!=null)n.putLong("RitualAltar",ritualAltar.asLong());')
s=rep(s,'if(n.contains("ArenaHome"))arenaHome=net.minecraft.core.BlockPos.of(n.getLong("ArenaHome"));','if(n.contains("ArenaHome"))arenaHome=net.minecraft.core.BlockPos.of(n.getLong("ArenaHome"));if(n.contains("RitualAltar"))ritualAltar=net.minecraft.core.BlockPos.of(n.getLong("RitualAltar"));')
p.write_text(s)
p=J/"ArenaRitual.java";s=p.read_text()
s=rep(s,"mob.setArenaHome(mob.blockPosition());","mob.setArenaHome(mob.blockPosition());mob.setRitualAltar(pos);")
s=rep(s,"final Set<String> used=new HashSet<>();","final Set<String> used=new HashSet<>(),defeated=new HashSet<>(),pendingRewards=new HashSet<>();")
s=rep(s,'l.used.add(v.getAsString());return l;','l.used.add(v.getAsString());for(var v:tag.getList("Defeated",8))l.defeated.add(v.getAsString());for(var v:tag.getList("PendingRewards",8))l.pendingRewards.add(v.getAsString());return l;')
s=rep(s,'tag.put("Used",list);return tag;','tag.put("Used",list);ListTag defeatedList=new ListTag();for(String v:defeated)defeatedList.add(StringTag.valueOf(v));tag.put("Defeated",defeatedList);ListTag pendingList=new ListTag();for(String v:pendingRewards)pendingList.add(StringTag.valueOf(v));tag.put("PendingRewards",pendingList);return tag;')
p.write_text(s)
# A compass skips defeated positions, but the normal locate command does not.
p=J/"ArenaLocator.java";s=p.read_text()
s=rep(s,"  return new Target(pos,verified);","  if(job.relic&&defeated(job,pos))return null;\n  return new Target(pos,verified);")
s=rep(s,"  return new Target(marker.above(2),true);","  if(job.relic&&defeated(job,marker.above(2)))return null;\n  return new Target(marker.above(2),true);")
s=rep(s," static void request(Search job,ChunkPos cp,Target prediction){",''' static boolean defeated(Search job,BlockPos destination){
  int id=Expansion.index(IDS,job.id);
  return id>=0&&ArenaRitual.ledger(job.world).defeated.contains(ArenaRitual.key(destination.below(),id));
 }
 static void request(Search job,ChunkPos cp,Target prediction){''')
# Old candidate limits were tuned for closer structures. Keep asynchronous
# generation tickets bounded, but allow a few more candidates to be verified.
s=s.replace("job.attempts>=4","job.attempts>=8")
s=rep(s,'String qualifier=target.verified()?"Found ":"Predicted ";','String qualifier=job.relic?"Found undefeated ":target.verified()?"Found ":"Predicted ";')
p.write_text(s)
p=J/"RelicItem.java";s=p.read_text()
s=rep(s,'Each arena can be awakened once.','Each arena can be awakened once; defeated arenas are skipped.')
p.write_text(s)
print("Added 32 moves, increased range and health, faster phases, persistent victory ledger and defeated-arena compass filtering.")
