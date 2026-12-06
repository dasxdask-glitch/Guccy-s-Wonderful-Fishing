from pathlib import Path
import json
ROOT=Path("FishingFrontier-Expanded-source")
J=ROOT/"src/main/java/dev/fishingfrontier"
RES=ROOT/"src/main/resources/data/fishingfrontier"
(J/"StructureSearch.java").write_text('''package dev.fishingfrontier;
import com.mojang.brigadier.arguments.StringArgumentType;
import net.minecraft.commands.Commands;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ChunkPos;
import java.util.Set;

final class StructureSearch {
 static final Set<String> IDS=Set.of("fishing_outpost","abandoned_cabin","sunken_sanctuary","frozen_shrine","astral_observatory","temple_of_the_seven_seas");
 static com.mojang.brigadier.builder.LiteralArgumentBuilder<CommandSourceStack> command(){
  return Commands.literal("locate").then(Commands.argument("structure",StringArgumentType.word())
   .suggests((c,b)->net.minecraft.commands.SharedSuggestionProvider.suggest(IDS,b))
   .executes(c->locate(c.getSource().getPlayerOrException(),StringArgumentType.getString(c,"structure"))));
 }
 static int locate(ServerPlayer p,String id){
  if(!IDS.contains(id)){p.sendSystemMessage(Component.literal("Unknown Fishing Frontier structure."));return 0;}
  ServerLevel w=(ServerLevel)p.level();
  if(id.equals("astral_observatory")?!w.dimension().equals(Level.END):!w.dimension().equals(Level.OVERWORLD)){
   p.sendSystemMessage(Component.literal(id.equals("astral_observatory")?"The Astral Observatory generates in the End.":"This structure generates in the Overworld."));return 0;
  }
  var registry=w.registryAccess().registryOrThrow(Registries.STRUCTURE);
  var structure=registry.get(ResourceLocation.fromNamespaceAndPath(FishingFrontier.ID,id));
  if(structure==null){p.sendSystemMessage(Component.literal("Structure is not registered. Check the installed version."));return 0;}
  ChunkPos center=p.chunkPosition();BlockPos nearest=null;double best=Double.MAX_VALUE;
  // Only inspect already-loaded full chunks; never load or generate terrain.
  for(int dz=-12;dz<=12;dz++)for(int dx=-12;dx<=12;dx++){
   var chunk=w.getChunkSource().getChunkNow(center.x+dx,center.z+dz);
   if(chunk==null)continue;
   var start=chunk.getStartForStructure(structure);
   if(start==null||!start.isValid())continue;
   BlockPos pos=start.getBoundingBox().getCenter();
   double distance=p.distanceToSqr(pos.getX()+.5,pos.getY()+.5,pos.getZ()+.5);
   if(distance<best){best=distance;nearest=pos;}
  }
  if(nearest==null){p.sendSystemMessage(Component.literal("No "+id+" in currently loaded chunks. Explore the matching biome, then try again. This search does not generate chunks."));return 0;}
  p.sendSystemMessage(Component.literal(Expansion.title(id)+" found at "+nearest.getX()+", "+nearest.getY()+", "+nearest.getZ()+" ("+Math.round(Math.sqrt(best))+" blocks away)."));
  return 1;
 }
}
''',encoding="utf-8")
p=J/"FishingEvents.java";s=p.read_text();anchor='event.getDispatcher().register(Commands.literal("frontier")';assert anchor in s
p.write_text(s.replace(anchor,anchor+'\n            .then(StructureSearch.command())',1),encoding="utf-8")
# Expand the natural habitat of outposts; shorten the search distance between
# candidate structure starts without making structures as common as small features.
updates={"fishing_outpost":(20,7,["river","beach","stony_shore","plains","meadow"]),
"abandoned_cabin":(24,8,["swamp","forest","taiga","birch_forest","dark_forest","old_growth_pine_taiga","old_growth_spruce_taiga"]),
"sunken_sanctuary":(26,9,["deep_ocean","deep_cold_ocean","deep_lukewarm_ocean","deep_frozen_ocean"]),
"frozen_shrine":(26,9,["snowy_plains","snowy_taiga","ice_spikes","frozen_river","snowy_slopes"]),
"astral_observatory":(26,9,["end_highlands","end_midlands"]),
"temple_of_the_seven_seas":(44,15,["deep_ocean","deep_frozen_ocean","deep_cold_ocean","deep_lukewarm_ocean"])}
for id,(spacing,separation,biomes) in updates.items():
 p=RES/"worldgen/structure_set"/(id+".json");d=json.loads(p.read_text());d["placement"]["spacing"]=spacing;d["placement"]["separation"]=separation;p.write_text(json.dumps(d,indent=2))
 p=RES/"tags/worldgen/biome/has_structure"/(id+".json");d=json.loads(p.read_text());d["values"]=["minecraft:"+b for b in biomes];p.write_text(json.dumps(d,indent=2))
print("Added loaded-chunk-only structure search and revised candidate spacing.")
