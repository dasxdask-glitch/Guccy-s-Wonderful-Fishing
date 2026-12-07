from pathlib import Path
import re,nbtlib
B=Path("FrontierBosses-source");J=B/"src/main/java/dev/frontierbosses";D=B/"src/main/resources/data/frontierbosses"
def rep(s,a,b):
 assert a in s,a
 return s.replace(a,b,1)
p=J/"Bosses.java";s=p.read_text()
i=s.index("  int choices=Math.min(MOVES[r.id].length,");j=s.index("  r.attack=index;r.lastAttack=index;",i)
s=s[:i]+'''  int choices=Math.min(MOVES[r.id].length,r.phase==0?6:r.phase==1?9:MOVES[r.id].length);
  int index=chooseMove(r,choices,dist,dir.y,m.getRandom());
  if(index<0)return;
  r.sequence++;
'''+s[j:]
s=rep(s,"int stuck=0;","int stuck=0; final java.util.ArrayDeque<Integer> recentMoves=new java.util.ArrayDeque<>();")
s=rep(s," static Move phaseMove(Run r,Move a){",''' static int chooseMove(Run r,int choices,double dist,double dy,net.minecraft.util.RandomSource rng){
  java.util.List<Integer> valid=new java.util.ArrayList<>();
  for(int k=0;k<choices;k++){
   Move a=phaseMove(r,MOVES[r.id][k]);
   boolean targeted=a.kind()==MARK||a.kind()==PILLARS;
   boolean viable=targeted||dist<=a.radius()+1.5;
   if(aquatic(r)&&Math.abs(dy)>4&&!targeted&&a.kind()!=DASH&&a.kind()!=BEAM&&a.kind()!=FAN&&a.kind()!=WAVE)viable=false;
   if(a.kind()==DONUT&&dist<2.1)viable=false;
   if(viable)valid.add(k);
  }
  if(valid.isEmpty())return -1;
  var fresh=valid.stream().filter(k->!r.recentMoves.contains(k)).toList();
  if(fresh.isEmpty())fresh=valid.stream().filter(k->k!=r.lastAttack).toList();
  if(fresh.isEmpty())fresh=valid;
  int pick=fresh.get(rng.nextInt(fresh.size()));
  r.recentMoves.addLast(pick);while(r.recentMoves.size()>3)r.recentMoves.removeFirst();
  return pick;
 }
 static Move phaseMove(Run r,Move a){''')
extras=[
[("Shell thunder","WAVE",35,24,12),("Reef breaker","FAN",36,22,14)],
[("Cursed anchor slam","SWEEP",34,22,7),("Phantom tide","DONUT",39,25,11)],
[("Icebreaker sweep","SWEEP",34,22,7),("Glacier beam","BEAM",37,24,22)],
[("Royal undertow","MARK",36,23,4),("Coral crescent","SWEEP",35,22,8)],
[("Molten shockwave","WAVE",36,24,18),("Lava burst","MARK",36,24,4.5)],
[("Gravity crescent","SWEEP",35,22,8),("Void eruption","PILLARS",41,25,4)],
[("Clockwork crescent","FAN",35,23,16),("Temporal rupture","PILLARS",40,24,4)],
[("Ancient tidal ring","WAVE",41,27,25),("Primordial fracture","MARK",42,26,5)]]
i=s.index(" static final Move[][] MOVES={");j=s.index("\n };",i)
lines=s[i:j].splitlines();rows=[k for k,l in enumerate(lines) if l.strip().startswith("{mv(")];assert len(rows)==8
for k,extra in zip(rows,extras):
 l=lines[k];idx=l.rfind("}")
 lines[k]=l[:idx]+''.join(',mv("%s",%s,%d,%d,%s)'%t for t in extra)+l[idx:]
s=s[:i]+"\n".join(lines)+s[j:]
s=rep(s,"new double[]{1,.82,.68,.60}","new double[]{1,.82,.76,.66}")
s=rep(s,"+r.phase*.085","+new double[]{0,.085,.12,.19}[r.phase]")
s=rep(s,"Math.max(8,28-r.phase*6)","new int[]{28,22,19,12}[r.phase]")
s=rep(s,"r.phase==0?26:r.phase==1?22:18","r.phase==0?26:r.phase==1?22:r.phase==2?22:19")
s=rep(s,"  Run r=ACTIVE.computeIfAbsent(m.getUUID(),k->new Run(m,owner));","  if(!ArenaLifecycle.validate(w,m))return;\n  Run r=ACTIVE.computeIfAbsent(m.getUUID(),k->new Run(m,owner));")
i=s.index(" static boolean withinArena(");j=s.index(" static double segment3(",i)
s=s[:i]+''' static boolean withinArena(Run r,Vec3 p,boolean boss){
  var pos=VictoryLoot.altar(r.mob,(ServerLevel)r.mob.level());
  return pos!=null&&ArenaLifecycle.inside(pos,r.id,p);
 }
'''+s[j:]
p.write_text(s)
ids=["river_guardian_grove","phantom_shipyard","frostjaw_glacier","drowned_king_palace","magma_forge","void_angler_vault","timekeeper_citadel","leviathan_throne"]
sizes=[list(map(int,nbtlib.load(D/"structure"/(id+".nbt"),gzipped=True)["size"])) for id in ids]
array=lambda values:"{"+",".join(map(str,values))+"}"
(J/"ArenaLifecycle.java").write_text('''package dev.frontierbosses;
import java.util.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.datafix.DataFixTypes;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.ChestBlockEntity;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
@EventBusSubscriber(modid=FrontierBosses.ID)
public final class ArenaLifecycle {
 static final int[] WIDTH='''+array([max(x[0],x[2]) for x in sizes])+''',HEIGHT='''+array([x[1] for x in sizes])+''';
 static final int ABANDON=2400,VICTORY=12000,EMPTY_GRACE=100,EXTRA_HEIGHT=16;
 static final class State extends SavedData{
  final Map<String,UUID> active=new HashMap<>();
  final Map<String,Long> ready=new HashMap<>();
  final Map<String,Long> empty=new HashMap<>();
  static State read(CompoundTag n,HolderLookup.Provider h){
   State s=new State();CompoundTag a=n.getCompound("Active"),r=n.getCompound("Ready");
   for(String k:a.getAllKeys())try{s.active.put(k,UUID.fromString(a.getString(k)));}catch(IllegalArgumentException ignored){}
   for(String k:r.getAllKeys())s.ready.put(k,r.getLong(k));return s;
  }
  @Override public CompoundTag save(CompoundTag n,HolderLookup.Provider h){
   CompoundTag a=new CompoundTag(),r=new CompoundTag();
   active.forEach((k,v)->a.putString(k,v.toString()));ready.forEach(r::putLong);
   n.put("Active",a);n.put("Ready",r);return n;
  }
 }
 static State state(ServerLevel w){return w.getDataStorage().computeIfAbsent(new SavedData.Factory<>(State::new,State::read,DataFixTypes.LEVEL),"frontierbosses_arena_lifecycle");}
 static boolean inside(BlockPos altar,int id,Vec3 p){
  double half=WIDTH[id]/2.0;
  return Math.abs(p.x-(altar.getX()+.5))<=half&&Math.abs(p.z-(altar.getZ()+.5))<=half
   &&p.y>=altar.getY()-1&&p.y<=altar.getY()+HEIGHT[id]-2+EXTRA_HEIGHT;
 }
 static boolean occupied(ServerLevel w,BlockPos pos,int id){
  for(ServerPlayer p:w.players())if(Bosses.canHit(p)&&inside(pos,id,p.position()))return true;
  return false;
 }
 static long remaining(ServerLevel w,BlockPos pos,int id){return Math.max(0,state(w).ready.getOrDefault(ArenaRitual.key(pos,id),0L)-w.getGameTime());}
 static String timer(long ticks){long sec=(ticks+19)/20;return (sec/60)+"m "+(sec%60)+"s";}
 static void begin(ServerLevel w,BlockPos pos,int id,FrontierBoss mob){
  State s=state(w);String k=ArenaRitual.key(pos,id);s.active.put(k,mob.getUUID());s.empty.remove(k);s.ready.remove(k);s.setDirty();mob.addTag("ff_managed_ritual");
 }
 static boolean validate(ServerLevel w,FrontierBoss m){
  BlockPos pos=VictoryLoot.altar(m,w);if(pos==null)return true;
  State s=state(w);String k=ArenaRitual.key(pos,m.variant());UUID active=s.active.get(k);
  if(m.getTags().contains("ff_managed_ritual")&&!m.getUUID().equals(active)){m.discard();return false;}
  if(s.ready.containsKey(k)||active!=null&&!active.equals(m.getUUID())){m.discard();return false;}
  if(active==null&&ArenaRitual.ledger(w).used.contains(k))begin(w,pos,m.variant(),m);
  return true;
 }
 static boolean canReward(ServerLevel w,FrontierBoss m,BlockPos pos){
  State s=state(w);String k=ArenaRitual.key(pos,m.variant());UUID active=s.active.get(k);
  return !s.ready.containsKey(k)&&(active==null?!m.getTags().contains("ff_managed_ritual"):active.equals(m.getUUID()));
 }
 static void end(ServerLevel w,BlockPos pos,int id,boolean victory){
  State s=state(w);String k=ArenaRitual.key(pos,id);s.active.remove(k);s.empty.remove(k);
  s.ready.put(k,w.getGameTime()+(victory?VICTORY:ABANDON));s.setDirty();
 }
 static boolean reset(ServerLevel w,BlockPos pos,int id){
  String k=ArenaRitual.key(pos,id);var l=ArenaRitual.ledger(w);
  if(!w.hasChunkAt(pos)||l.pendingRewards.contains(k)||remaining(w,pos,id)>0)return false;
  // Never erase unclaimed rewards; remove only an empty named victory cache.
  for(BlockPos cp:List.of(pos,pos.above())){
   if(w.getBlockEntity(cp) instanceof ChestBlockEntity chest){
    if(!chest.getName().getString().equals(VictoryLoot.name(id).getString())||!chest.isEmpty())return false;
    w.removeBlock(cp,false);
   }
  }
  if(!w.getBlockState(pos.below()).is(Blocks.LODESTONE))return false;
  if(!w.getBlockState(pos).is(Blocks.CRYING_OBSIDIAN)&&!w.getBlockState(pos).is(Blocks.CHISELED_DEEPSLATE)&&!w.getBlockState(pos).canBeReplaced())return false;
  w.setBlockAndUpdate(pos,Blocks.CHISELED_DEEPSLATE.defaultBlockState());
  l.used.remove(k);l.setDirty();
  State s=state(w);s.ready.remove(k);s.setDirty();return true;
 }
 static int id(String k){return Integer.parseInt(k.substring(0,k.indexOf(':')));}
 static BlockPos pos(String k){return BlockPos.of(Long.parseLong(k.substring(k.indexOf(':')+1)));}
 @SubscribeEvent public static void tick(ServerTickEvent.Post e){
  for(ServerLevel w:e.getServer().getAllLevels()){
   State s=state(w);
   for(String k:new ArrayList<>(s.active.keySet())){
    int id=id(k);BlockPos p=pos(k);UUID uuid=s.active.get(k);
    if(occupied(w,p,id)){s.empty.remove(k);continue;}
    long since=s.empty.computeIfAbsent(k,unused->w.getGameTime());
    if(w.getGameTime()-since<EMPTY_GRACE)continue;
    var entity=w.getEntity(uuid);
    if(entity instanceof FrontierBoss m){
     w.sendParticles(ParticleTypes.REVERSE_PORTAL,m.getX(),m.getY()+.8,m.getZ(),12,.5,.5,.5,.02);
     m.discard();
    }
    end(w,p,id,false);
   }
   if(w.getGameTime()%20!=0)continue;
   for(String k:new ArrayList<>(s.ready.keySet())){
    BlockPos p=pos(k);if(w.hasChunkAt(p))reset(w,p,id(k));
   }
  }
 }
}
''')
p=J/"ArenaRitual.java";s=p.read_text()
s,n=re.subn(r'String\[\] MATERIALS=\{[^}]+\}', 'String[] MATERIALS={"minecraft:nautilus_shell","minecraft:gold_block","minecraft:blue_ice","minecraft:heart_of_the_sea","minecraft:magma_cream","minecraft:ender_eye","minecraft:clock","minecraft:netherite_scrap"}',s,count=1);assert n==1
s,n=re.subn(r'int\[\] COST=\{[^}]+\}', 'int[] COST={1,1,3,1,8,4,2,2}',s,count=1);assert n==1
s=rep(s,'return w.getBlockState(pos).is(Blocks.CHISELED_DEEPSLATE)&&w.getBlockState(pos.below()).is(Blocks.LODESTONE);','return (w.getBlockState(pos).is(Blocks.CHISELED_DEEPSLATE)||w.getBlockState(pos).is(Blocks.CRYING_OBSIDIAN))&&w.getBlockState(pos.below()).is(Blocks.LODESTONE);')
s=rep(s,'if(ledger(w).used.contains(key(pos,id))){say(p,"This arena\'s ritual has already been completed.");return;}','''if(ledger(w).used.contains(key(pos,id))){
   long remaining=ArenaLifecycle.remaining(w,pos,id);
   if(remaining>0){say(p,"Ritual resets in "+ArenaLifecycle.timer(remaining)+".");return;}
   if(ArenaLifecycle.state(w).active.containsKey(key(pos,id))){say(p,"The guardian is still active.");return;}
   if(!ArenaLifecycle.reset(w,pos,id)){say(p,"Claim the victory cache and clear the altar first.");return;}
  }''')
s=rep(s,'Ledger l=ledger(w);l.used.add(key(pos,id));l.setDirty();','Ledger l=ledger(w);l.used.add(key(pos,id));l.setDirty();ArenaLifecycle.begin(w,pos,id,mob);')
p.write_text(s)
p=J/"VictoryLoot.java";s=p.read_text()
s=rep(s,'if(!ledger.used.contains(key)||!ledger.defeated.add(key))return false;','if(!ledger.used.contains(key)||!ArenaLifecycle.canReward(w,m,pos))return false;\n  ledger.defeated.add(key);ArenaLifecycle.end(w,pos,id,true);')
# The victory flag remains permanent for compass guidance; reset only the active encounter.
p.write_text(s)
p=J/"RelicItem.java";s=p.read_text()
s=rep(s,"Each arena can be awakened once; defeated arenas are skipped.","Reusable altar: 2min after retreat, 10min after victory. Compass skips defeated arenas.")
p.write_text(s)
# The test explicitly checks repeatable altar reset without erasing loot.
p=J/"WorldgenSmoke.java";s=p.read_text()
s=rep(s,'mob.discard();System.out.println("FRONTIER_VICTORY_CACHE_PASS");','''if(ArenaLifecycle.remaining(w,altar,1)<=0){fail(server,"Missing reset timer");return;}
   ArenaLifecycle.state(w).ready.put(ArenaRitual.key(altar,1),w.getGameTime()-1);
   if(ArenaLifecycle.reset(w,altar,1)){fail(server,"Reset destroyed unclaimed loot");return;}
   chest.clearContent();
   if(!ArenaLifecycle.reset(w,altar,1)||ledger.used.contains(ArenaRitual.key(altar,1))||!ArenaLocator.defeated(job,found.pos())){
    fail(server,"Reset did not preserve permanent victory history");return;
   }
   if(!ArenaLifecycle.inside(altar,1,net.minecraft.world.phys.Vec3.atCenterOf(altar).add(0,8,0))||
      !ArenaLifecycle.inside(altar,1,net.minecraft.world.phys.Vec3.atCenterOf(altar).add(0,ArenaLifecycle.HEIGHT[1]+12,0))||
      ArenaLifecycle.inside(altar,1,net.minecraft.world.phys.Vec3.atCenterOf(altar).add(0,ArenaLifecycle.HEIGHT[1]+16,0))||
      ArenaLifecycle.inside(altar,1,net.minecraft.world.phys.Vec3.atCenterOf(altar).add(100,0,0))){
    fail(server,"Arena bounds incorrect");return;
   }
   mob.discard();System.out.println("FRONTIER_ARENA_RESET_PASS");System.out.println("FRONTIER_VICTORY_CACHE_PASS");''')
p.write_text(s)
p=B/"build.gradle";p.write_text(rep(p.read_text(),"version = '1.2.1'","version = '1.2.2'"))
p=B/"src/main/resources/META-INF/neoforge.mods.toml";p.write_text(rep(p.read_text(),'version="1.2.1"','version="1.2.2"'))
print("Added varied attack selection, 16 new patterns, arena occupancy and repeatable ritual cooldowns.")
