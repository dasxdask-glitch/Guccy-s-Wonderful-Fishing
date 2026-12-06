from pathlib import Path
import json,gzip,struct
ROOT=Path("FishingFrontier-Expanded-source")
J=ROOT/"src/main/java/dev/fishingfrontier"
RES=ROOT/"src/main/resources/data/fishingfrontier"
# The 1.21.1 jigsaw implementation only adds the start piece to the
# pieces builder when maxDepth > 0. Single-piece structures need size 1.
expected={"fishing_outpost","abandoned_cabin","sunken_sanctuary","frozen_shrine","astral_observatory","temple_of_the_seven_seas","river_guardian_grove","phantom_shipyard","frostjaw_glacier","drowned_king_palace","magma_forge","void_angler_vault","timekeeper_citadel","leviathan_throne"}
seen=set()
for p in (RES/"worldgen/structure").glob("*.json"):
 d=json.loads(p.read_text())
 if d["type"]=="minecraft:jigsaw":
  d["size"]=1
  p.write_text(json.dumps(d,indent=2))
  seen.add(p.stem)
  pool=json.loads((RES/"worldgen/template_pool"/(p.stem+".json")).read_text())
  assert len(pool["elements"])==1
  location=pool["elements"][0]["element"]["location"]
  assert location=="fishingfrontier:"+p.stem
  template=RES/"structure"/(p.stem+".nbt")
  data=gzip.decompress(template.read_bytes())
  assert data[:3]==b"\x0a\x00\x00" and len(data)>100,template
assert seen==expected,(seen,expected)
# Increase candidate frequency for small swamp biomes.
p=RES/"worldgen/structure_set/phantom_shipyard.json"
d=json.loads(p.read_text());d["placement"]["spacing"]=18;d["placement"]["separation"]=6
p.write_text(json.dumps(d,indent=2))
print("Validated 14 templates and set all jigsaw generation depths to 1.")
(J/"ArenaLocator.java").write_text(r'''package dev.fishingfrontier;

import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.level.levelgen.structure.placement.RandomSpreadStructurePlacement;
import net.minecraft.world.phys.Vec3;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.item.ItemStack;
import java.util.*;

final class ArenaLocator {
 static final String[] IDS={"river_guardian_grove","phantom_shipyard","frostjaw_glacier","drowned_king_palace","magma_forge","void_angler_vault","timekeeper_citadel","leviathan_throne"};
 static final String[] NAMES={"River Guardian Grove","Phantom Shipyard","Frostjaw Glacier","Drowned King Palace","Magma Forge","Void Angler Vault","Timekeeper Citadel","Leviathan Throne"};
 static final String[] HABITATS={"rivers and meadows","swamps","snowy biomes","deep oceans","Nether wastes and basalt deltas","outer End islands","deserts and badlands","deep oceans"};
 static final Map<ServerPlayer,Search> SEARCHES=new WeakHashMap<>();
 static final Map<ServerPlayer,Trail> TRAILS=new WeakHashMap<>();
 record Trail(ServerLevel world,Vec3 start,Vec3 direction,int age){}
 record Target(BlockPos pos,boolean verified){}
 static final class Search{
  final ServerLevel world;final Structure structure;final String id;final String label;
  final boolean relic;final List<ChunkPos> candidates;int next=0;
  Search(ServerLevel w,Structure s,String id,String name,boolean relic,List<ChunkPos> chunks){
   this.world=w;this.structure=s;this.id=id;this.label=name;this.relic=relic;this.candidates=chunks;
  }
 }
 static boolean begin(ServerPlayer p,String id,boolean relic){
  ServerLevel w=(ServerLevel)p.level();
  Search previous=SEARCHES.get(p);
  if(previous!=null&&previous.world==w&&previous.id.equals(id)){
   p.displayClientMessage(Component.literal("Searching "+previous.label+" ("+previous.next+"/"+previous.candidates.size()+")..."),true);return true;
  }
  var structure=w.registryAccess().registryOrThrow(Registries.STRUCTURE).get(ResourceLocation.fromNamespaceAndPath(FishingFrontier.ID,id));
  var set=w.registryAccess().registryOrThrow(Registries.STRUCTURE_SET).get(ResourceLocation.fromNamespaceAndPath(FishingFrontier.ID,id));
  if(structure==null||set==null||!(set.placement() instanceof RandomSpreadStructurePlacement placement)){
   p.sendSystemMessage(Component.literal("Structure is not registered: "+id));return false;
  }
  if(!w.getServer().getWorldData().worldGenOptions().generateStructures()){
   p.sendSystemMessage(Component.literal("Structure generation is disabled in this world."));return false;
  }
  int spacing=placement.spacing();ChunkPos center=p.chunkPosition();
  int rx=Math.floorDiv(center.x,spacing),rz=Math.floorDiv(center.z,spacing);
  List<ChunkPos> candidates=new ArrayList<>(625);
  // Only test the native placement grid, closest candidates first.
  // Never create a chunk ticket or call a blocking vanilla locate.
  for(int dz=-12;dz<=12;dz++)for(int dx=-12;dx<=12;dx++){
   ChunkPos cp=placement.getPotentialStructureChunk(w.getSeed(),(rx+dx)*spacing,(rz+dz)*spacing);
   if(id.equals("void_angler_vault")&&Math.hypot(cp.getMiddleBlockX(),cp.getMiddleBlockZ())<1024)continue;
   candidates.add(cp);
  }
  final double x=p.getX(),z=p.getZ();
  candidates.sort(Comparator.comparingDouble(cp->Math.hypot(cp.getMiddleBlockX()-x,cp.getMiddleBlockZ()-z)));
  String label=Expansion.title(id);
  for(int i=0;i<IDS.length;i++)if(IDS[i].equals(id))label=NAMES[i];
  SEARCHES.put(p,new Search(w,structure,id,label,relic,candidates));TRAILS.remove(p);
  p.displayClientMessage(Component.literal("Searching for "+label+"..."),true);
  return true;
 }
 static Target candidate(Search job,ChunkPos cp){
  ServerLevel w=job.world;var source=w.getChunkSource();
  var loaded=source.getChunkNow(cp.x,cp.z);
  StructureStart start;boolean verified=loaded!=null;
  if(loaded!=null)start=loaded.getStartForStructure(job.structure);
  else{
   // Use Minecraft's real generation-start calculation, including actual
   // jigsaw rotation, center position, heightmap and valid biome predicate.
   // This computes a start only: it does not place blocks, entities or chunks.
   var generator=source.getGenerator();
   start=job.structure.generate(w.registryAccess(),generator,generator.getBiomeSource(),source.randomState(),w.getStructureManager(),w.getSeed(),cp,0,w,job.structure.biomes()::contains);
  }
  if(start==null||!start.isValid())return null;
  var box=start.getBoundingBox();BlockPos pos=new BlockPos(box.getCenter().getX(),box.minY()+2,box.getCenter().getZ());
  return new Target(pos,verified);
 }
 static void guide(ServerPlayer p,int id,ItemStack stack){
  ServerLevel w=(ServerLevel)p.level();
  if(id==4?!w.dimension().equals(Level.NETHER):id==5?!w.dimension().equals(Level.END):!w.dimension().equals(Level.OVERWORLD)){
   p.displayClientMessage(Component.literal("Find "+NAMES[id]+" in "+(id==4?"the Nether":id==5?"the outer End":"the Overworld")+"."),true);return;
  }
  if(p.getCooldowns().isOnCooldown(stack.getItem()))return;
  p.getCooldowns().addCooldown(stack.getItem(),80);
  begin(p,IDS[id],true);
 }
 static void finish(ServerPlayer p,Search job,Target target){
  if(target==null){
   p.sendSystemMessage(Component.literal("No "+job.label+" found within the bounded search. Travel farther into new terrain and try again."));return;
  }
  BlockPos pos=target.pos();
  double dx=pos.getX()+.5-p.getX(),dz=pos.getZ()+.5-p.getZ(),d=Math.hypot(dx,dz);
  String qualifier=target.verified()?"Found ":"Predicted ";
  if(!job.relic){
   p.sendSystemMessage(Component.literal(qualifier+job.label+" at "+pos.getX()+", "+pos.getY()+", "+pos.getZ()+" ("+Math.round(d)+" blocks)."+(target.verified()?"":" Requires new chunks if this area was generated on an older version.")));return;
  }
  String[] compass={"E","SE","S","SW","W","NW","N","NE"};
  String direction=compass[Math.floorMod((int)Math.round(Math.atan2(dz,dx)/(Math.PI/4)),8)];
  if(d<18)p.displayClientMessage(Component.literal(qualifier+job.label+" nearby at Y "+pos.getY()+(target.verified()?"":" (new terrain required).")),true);
  else{
   Vec3 v=new Vec3(dx/d,.16,dz/d).normalize();TRAILS.put(p,new Trail(job.world,p.position().add(0,1.8,0),v,0));
   p.displayClientMessage(Component.literal(qualifier+job.label+" - "+direction+" - "+Math.round(d)+" blocks"),true);
  }
  job.world.playSound(null,p.blockPosition(),SoundEvents.AMETHYST_BLOCK_CHIME,SoundSource.PLAYERS,.8f,1.25f);
 }
 static void tick(ServerPlayer p){
  Search job=SEARCHES.get(p);
  if(job!=null){
   if(job.world!=p.level()||!p.isAlive())SEARCHES.remove(p);
   else{
    // At most two candidate computations per player tick and a 5ms
    // budget between candidates. A single noise evaluation can exceed it.
    long deadline=System.nanoTime()+5_000_000L;Target found=null;
    for(int k=0;k<2&&job.next<job.candidates.size();k++){
     if(k>0&&System.nanoTime()>deadline)break;
     ChunkPos cp=job.candidates.get(job.next++);
     found=candidate(job,cp);if(found!=null)break;
    }
    if(found!=null||job.next>=job.candidates.size()){SEARCHES.remove(p);finish(p,job,found);}
    else if(p.tickCount%40==0)p.displayClientMessage(Component.literal("Searching "+job.label+" ("+job.next+"/"+job.candidates.size()+")..."),true);
   }
  }
  Trail t=TRAILS.get(p);if(t==null)return;
  if(t.world()!=p.level()||t.age()>=42){TRAILS.remove(p);return;}
  Vec3 v=t.start().add(t.direction().scale(t.age()*.34));
  t.world().sendParticles(ParticleTypes.END_ROD,v.x,v.y,v.z,3,.07,.07,.07,.005);
  t.world().sendParticles(ParticleTypes.ENCHANT,v.x,v.y,v.z,5,.12,.12,.12,.02);
  TRAILS.put(p,new Trail(t.world(),t.start(),t.direction(),t.age()+1));
 }
}
''',encoding="utf-8")
# Route the built-in safe command through the same multi-tick locator
# so it can also predict newly generated structures rather than only loaded ones.
p=J/"StructureSearch.java";s=p.read_text()
i=s.index("  var registry=w.registryAccess()")
s=s[:i]+'''  return ArenaLocator.begin(p,id,false)?1:0;
 }
}
'''
p.write_text(s)
g=ROOT/"build.gradle";s=g.read_text();assert "version = '0.8.0'" in s;g.write_text(s.replace("version = '0.8.0'","version = '0.8.1'"))
t=ROOT/"src/main/resources/META-INF/neoforge.mods.toml";s=t.read_text();assert 'version="0.8.0"' in s;t.write_text(s.replace('version="0.8.0"','version="0.8.1"'))
print("Installed multi-tick native generation-start search for all fourteen structures.")
