from pathlib import Path
import nbtlib
from nbtlib import Compound,List,Int,String
ROOT=Path("FishingFrontier-Expanded-source")
J=ROOT/"src/main/java/dev/fishingfrontier"
RES=ROOT/"src/main/resources/data/fishingfrontier"
# Add a physical, rotation-independent verification block under every structure.
# All current templates have odd horizontal dimensions.
for p in (RES/"structure").glob("*.nbt"):
    n=nbtlib.load(p,gzipped=True)
    size=[int(v) for v in n["size"]]
    assert size[0]%2 and size[2]%2,(p,size)
    x,z=size[0]//2,size[2]//2
    state=len(n["palette"])
    n["palette"].append(Compound({"Name":String("minecraft:lodestone")}))
    pos=[x,0,z]
    for b in n["blocks"]:
        if [int(v) for v in b["pos"]]==pos:
            b["state"]=Int(state);b.pop("nbt",None);break
    else:n["blocks"].append(Compound({"pos":List[Int](pos),"state":Int(state)}))
    n.save(p,gzipped=True)
    print("Physical marker:",p.stem,pos)
p=J/"ArenaLocator.java";s=p.read_text()
def rep(a,b):
    global s
    if a not in s:raise RuntimeError("Missing locator anchor: "+a[:100])
    s=s.replace(a,b,1)
rep("import net.minecraft.server.level.ServerPlayer;","""import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.level.TicketType;
import net.minecraft.world.level.block.Blocks;""")
rep(" static final Map<ServerPlayer,Search> SEARCHES=", """ static final TicketType<UUID> VERIFY=TicketType.create("fishingfrontier_verify",Comparator.<UUID>naturalOrder(),1200);
 static final Map<ServerPlayer,Search> SEARCHES=""")
rep("final boolean relic;final List<ChunkPos> candidates;int next=0;","""final boolean relic;final List<ChunkPos> candidates;int next=0,attempts=0,wait=0;
  final UUID ticket=UUID.randomUUID();ChunkPos pending,center;BlockPos marker;
  void release(){
   if(pending!=null)world.getChunkSource().removeRegionTicket(VERIFY,pending,0,ticket);
   if(center!=null&&!center.equals(pending))world.getChunkSource().removeRegionTicket(VERIFY,center,0,ticket);
   pending=null;center=null;marker=null;wait=0;
  }""")
rep("  SEARCHES.put(p,new Search(w,structure,id,label,relic,candidates));","  if(previous!=null)previous.release();SEARCHES.put(p,new Search(w,structure,id,label,relic,candidates));")
rep("  var box=start.getBoundingBox();BlockPos pos=new BlockPos(box.getCenter().getX(),box.minY()+2,box.getCenter().getZ());\n  return new Target(pos,verified);","""  var box=start.getBoundingBox();BlockPos pos=new BlockPos(box.getCenter().getX(),box.minY()+2,box.getCenter().getZ());
  return new Target(pos,verified);
 }
 static void request(Search job,ChunkPos cp,Target prediction){
  job.pending=cp;job.marker=prediction.pos().below(2);job.center=new ChunkPos(job.marker);job.attempts++;
  job.world.getChunkSource().addRegionTicket(VERIFY,job.pending,0,job.ticket);
  if(!job.center.equals(job.pending))job.world.getChunkSource().addRegionTicket(VERIFY,job.center,0,job.ticket);
 }
 static Target verified(Search job){
  var source=job.world.getChunkSource();
  var startChunk=source.getChunkNow(job.pending.x,job.pending.z);
  var markerChunk=source.getChunkNow(job.center.x,job.center.z);
  if(startChunk==null||markerChunk==null)return null;
  var start=startChunk.getStartForStructure(job.structure);
  if(start==null||!start.isValid())return null;
  var box=start.getBoundingBox();BlockPos marker=new BlockPos(box.getCenter().getX(),box.minY(),box.getCenter().getZ());
  if(!new ChunkPos(marker).equals(job.center))return null;
  if(!markerChunk.getBlockState(marker).is(Blocks.LODESTONE))return null;
  return new Target(marker.above(2),true);""")
# Replace the prediction-only tick with non-blocking chunk verification.
i=s.index("  Search job=SEARCHES.get(p);",s.index(" static void tick(ServerPlayer p)"))
j=s.index("  Trail t=TRAILS.get(p);",i)
s=s[:i]+'''  Search job=SEARCHES.get(p);
  if(job!=null){
   if(job.world!=p.level()||!p.isAlive()){job.release();SEARCHES.remove(p);}
   else{
    Target found=advance(job);
    if(found!=null){job.release();SEARCHES.remove(p);finish(p,job,found);}
    else if(job.pending==null&&(job.next>=job.candidates.size()||job.attempts>=4)){job.release();SEARCHES.remove(p);finish(p,job,null);}
    else if(p.tickCount%40==0)p.displayClientMessage(Component.literal(job.pending!=null?"Checking that the arena actually exists...":"Searching "+job.label+" ("+job.next+"/"+job.candidates.size()+")..."),true);
   }
  }
'''+s[j:]
rep(" static void tick(ServerPlayer p){", """ static Target advance(Search job){
  if(job.pending!=null){
   Target actual=verified(job);
   if(actual!=null)return actual;
   var source=job.world.getChunkSource();
   boolean loaded=source.getChunkNow(job.pending.x,job.pending.z)!=null&&source.getChunkNow(job.center.x,job.center.z)!=null;
   if(loaded||++job.wait>=600)job.release();
   return null;
  }
  if(job.attempts>=4||job.next>=job.candidates.size())return null;
  // One candidate per tick. Only request chunks for plausible starts,
  // never use getChunk() or wait synchronously for their generation.
  ChunkPos cp=job.candidates.get(job.next++);
  Target prediction=candidate(job,cp);
  if(prediction!=null)request(job,cp,prediction);
  return null;
 }
 static void tick(ServerPlayer p){""")
rep("No \"+job.label+\" found within the bounded search. Travel farther into new terrain and try again.","No confirmed \"+job.label+\" found. This version only reports arenas with physical verification markers. Explore new terrain or create a fresh world.")
p.write_text(s)
# Headless integration smoke test. Runs only with the explicit CI JVM property.
(J/"WorldgenSmoke.java").write_text('''package dev.fishingfrontier;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.structure.placement.RandomSpreadStructurePlacement;
import java.util.*;

@EventBusSubscriber(modid=FishingFrontier.ID)
public final class WorldgenSmoke {
 static ArenaLocator.Search job;
 static int age;
 static boolean finished;
 @SubscribeEvent public static void tick(ServerTickEvent.Post event){
  if(!Boolean.getBoolean("frontier.worldgenSmoke")||finished)return;
  var server=event.getServer();var w=server.overworld();
  if(job==null){
   String id="phantom_shipyard";
   var structure=w.registryAccess().registryOrThrow(Registries.STRUCTURE).get(ResourceLocation.fromNamespaceAndPath(FishingFrontier.ID,id));
   var set=w.registryAccess().registryOrThrow(Registries.STRUCTURE_SET).get(ResourceLocation.fromNamespaceAndPath(FishingFrontier.ID,id));
   if(structure==null||set==null||!(set.placement() instanceof RandomSpreadStructurePlacement placement)){fail(server,"Missing structure or placement");return;}
   int spacing=placement.spacing();List<ChunkPos> candidates=new ArrayList<>();
   for(int z=-12;z<=12;z++)for(int x=-12;x<=12;x++)candidates.add(placement.getPotentialStructureChunk(w.getSeed(),x*spacing,z*spacing));
   candidates.sort(Comparator.comparingDouble(cp->Math.hypot(cp.getMiddleBlockX(),cp.getMiddleBlockZ())));
   job=new ArenaLocator.Search(w,structure,id,"Phantom Shipyard",false,candidates);
  }
  ArenaLocator.Target found=ArenaLocator.advance(job);
  if(found!=null){job.release();finished=true;System.out.println("FRONTIER_WORLDGEN_PASS: Phantom Shipyard generated with physical marker at "+found.pos());server.halt(false);}
  else if(++age>4800||(job.pending==null&&(job.attempts>=4||job.next>=job.candidates.size())))fail(server,"No physical Phantom Shipyard verified");
 }
 static void fail(net.minecraft.server.MinecraftServer server,String reason){if(job!=null)job.release();finished=true;System.out.println("FRONTIER_WORLDGEN_FAIL: "+reason);server.halt(false);}
}
''')
g=ROOT/"build.gradle";s=g.read_text().replace("version = '0.8.1'","version = '0.8.2'")
s=s.replace("server { server(); programArgument '--nogui' }","server { server(); programArgument '--nogui'; if (System.getenv('FRONTIER_WORLDGEN_SMOKE') == '1') systemProperty 'frontier.worldgenSmoke', 'true' }")
g.write_text(s)
t=ROOT/"src/main/resources/META-INF/neoforge.mods.toml";t.write_text(t.read_text().replace('version="0.8.1"','version="0.8.2"'))
print("Installed actual structure verification and headless generation smoke test.")
