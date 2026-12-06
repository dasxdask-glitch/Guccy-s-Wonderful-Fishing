from pathlib import Path
import re,json
ROOT=Path("FishingFrontier-Expanded-source")
J=ROOT/"src/main/java/dev/fishingfrontier"
RES=ROOT/"src/main/resources"
def edit(name,fn):
    p=J/name;p.write_text(fn(p.read_text()),encoding="utf-8")
def rep(s,a,b):
    if a not in s:raise RuntimeError("Missing arena anchor: "+a[:140])
    return s.replace(a,b,1)
(J/"ArenaLocator.java").write_text('''package dev.fishingfrontier;
import net.minecraft.core.BlockPos;
import net.minecraft.core.QuartPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.structure.placement.RandomSpreadStructurePlacement;
import net.minecraft.world.phys.Vec3;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.entity.projectile.EyeOfEnder;
import java.util.*;

final class ArenaLocator {
 static final String[] IDS={"river_guardian_grove","phantom_shipyard","frostjaw_glacier","drowned_king_palace","magma_forge","void_angler_vault","timekeeper_citadel","leviathan_throne"};
 static final String[] NAMES={"River Guardian Grove","Phantom Shipyard","Frostjaw Glacier","Drowned King Palace","Magma Forge","Void Angler Vault","Timekeeper Citadel","Leviathan Throne"};
 static final String[] HABITATS={"rivers and meadows","swamps","snowy biomes","deep oceans","Nether wastes and basalt deltas","outer End islands","deserts and badlands","deep oceans"};
 static final int[] SPACING={24,28,28,30,28,28,30,44};
 static final Set<String>[] BIOMES=biomes();
 @SuppressWarnings("unchecked") static Set<String>[] biomes(){return new Set[]{
  Set.of("river","plains","meadow"),Set.of("swamp","mangrove_swamp"),
  Set.of("snowy_plains","snowy_taiga","ice_spikes","frozen_river","snowy_slopes"),
  Set.of("deep_ocean","deep_cold_ocean","deep_lukewarm_ocean","deep_frozen_ocean"),
  Set.of("nether_wastes","basalt_deltas","crimson_forest"),Set.of("end_highlands","end_midlands"),
  Set.of("desert","badlands","wooded_badlands"),Set.of("deep_ocean","deep_cold_ocean","deep_frozen_ocean","deep_lukewarm_ocean")};}
 record Target(BlockPos pos,boolean verified){}
 // A bounded seed/biome prediction. Reads only loaded chunks and samples the
 // climate generator for other candidates; never asks the chunk source to generate terrain.
 static Target search(ServerPlayer p,int id){
  ServerLevel w=(ServerLevel)p.level();
  var structure=w.registryAccess().registryOrThrow(Registries.STRUCTURE).get(ResourceLocation.fromNamespaceAndPath(FishingFrontier.ID,IDS[id]));
  var set=w.registryAccess().registryOrThrow(Registries.STRUCTURE_SET).get(ResourceLocation.fromNamespaceAndPath(FishingFrontier.ID,IDS[id]));
  if(structure==null||set==null||!(set.placement() instanceof RandomSpreadStructurePlacement placement))return null;
  var source=w.getChunkSource();
  var generator=source.getGenerator();
  var sampler=source.randomState().sampler();
  ChunkPos c=p.chunkPosition();int spacing=SPACING[id];
  int rx=Math.floorDiv(c.x,spacing),rz=Math.floorDiv(c.z,spacing);
  Target best=null;double score=Double.MAX_VALUE;
  // 81 candidates maximum; prefer real generated starts over nearby unverified predictions.
  for(int dz=-4;dz<=4;dz++)for(int dx=-4;dx<=4;dx++){
   ChunkPos cp=placement.getPotentialStructureChunk(w.getSeed(),(rx+dx)*spacing,(rz+dz)*spacing);
   if(id==5&&Math.hypot(cp.getMiddleBlockX(),cp.getMiddleBlockZ())<1024)continue;
   BlockPos pos=new BlockPos(cp.getMiddleBlockX(),id==4?50:64,cp.getMiddleBlockZ());
   var loaded=source.getChunkNow(cp.x,cp.z);boolean verified=false;
   if(loaded!=null){
    var start=loaded.getStartForStructure(structure);
    if(start==null||!start.isValid())continue;
    pos=start.getBoundingBox().getCenter();verified=true;
   }else{
    // Match the structure's permitted biomes at several likely terrain elevations.
    boolean match=false;
    for(int y:id==4?new int[]{48}:id==3||id==7?new int[]{35,50,62}:new int[]{64,80,100,128}){
     var biome=generator.getBiomeSource().getNoiseBiome(QuartPos.fromBlock(pos.getX()),QuartPos.fromBlock(y),QuartPos.fromBlock(pos.getZ()),sampler);
     String key=biome.unwrapKey().map(k->k.location().getPath()).orElse("");
     if(BIOMES[id].contains(key)){match=true;break;}
    }
    if(!match)continue;
   }
   double d=Math.hypot(pos.getX()-p.getX(),pos.getZ()-p.getZ())+(verified?0:96);
   if(d<score){score=d;best=new Target(pos,verified);}
  }
  return best;
 }
 // Reusable locator: visual stream flies toward the chosen arena without consuming the relic.
 static final Map<UUID,Trail> TRAILS=new HashMap<>();
 record Trail(ServerLevel world,Vec3 start,Vec3 direction,int age){}
 static void guide(ServerPlayer p,int id,ItemStack stack){
  ServerLevel w=(ServerLevel)p.level();
  if(id==4?!w.dimension().equals(Level.NETHER):id==5?!w.dimension().equals(Level.END):!w.dimension().equals(Level.OVERWORLD)){
   p.displayClientMessage(Component.literal("Find "+NAMES[id]+" in "+(id==4?"the Nether":id==5?"the outer End":"the Overworld")+"."),true);return;
  }
  if(p.getCooldowns().isOnCooldown(stack.getItem()))return;
  p.getCooldowns().addCooldown(stack.getItem(),80);
  Target target=search(p,id);
  if(target==null){p.displayClientMessage(Component.literal("No nearby arena signal. Explore "+HABITATS[id]+" and try again."),true);return;}
  double dx=target.pos().getX()+.5-p.getX(),dz=target.pos().getZ()+.5-p.getZ(),d=Math.hypot(dx,dz);
  if(d<18){
   p.displayClientMessage(Component.literal(NAMES[id]+(target.verified()?" is nearby at Y "+target.pos().getY()+".":" may be near here. Explore the area to confirm.")),true);
  }else{
   Vec3 v=new Vec3(dx/d,.16,dz/d).normalize();TRAILS.put(p.getUUID(),new Trail(w,p.position().add(0,1.8,0),v,0));
   String[] compass={"E","SE","S","SW","W","NW","N","NE"};
   String direction=compass[Math.floorMod((int)Math.round(Math.atan2(dz,dx)/(Math.PI/4)),8)];
   p.displayClientMessage(Component.literal((target.verified()?"Arena detected: ":"Relic signal: ")+NAMES[id]+" • "+direction+" • "+Math.round(d)+" blocks"+(target.verified()?"":" (estimated)")),true);
  }
  w.playSound(null,p.blockPosition(),SoundEvents.AMETHYST_BLOCK_CHIME,SoundSource.PLAYERS,.8f,1.25f);
 }
 static void tick(ServerPlayer p){
  Trail t=TRAILS.get(p.getUUID());if(t==null)return;
  if(t.world()!=p.level()||t.age()>=42){TRAILS.remove(p.getUUID());return;}
  Vec3 v=t.start().add(t.direction().scale(t.age()*.34));
  t.world().sendParticles(ParticleTypes.END_ROD,v.x,v.y,v.z,3,.07,.07,.07,.005);
  t.world().sendParticles(ParticleTypes.ENCHANT,v.x,v.y,v.z,5,.12,.12,.12,.02);
  TRAILS.put(p.getUUID(),new Trail(t.world(),t.start(),t.direction(),t.age()+1));
 }
}
''',encoding="utf-8")
def boss(s):
    # Delete the entire old public relic summon entry point.
    i=s.index(" static boolean summon(");j=s.index(" static void say(",i)
    s=s[:i]+s[j:]
    s=rep(s,"UUID owner=owner(m);if(owner==null){m.fighting(false);return;}","UUID owner=owner(m);if(!m.getTags().contains(\"ff_arena\")){m.fighting(false);return;}if(m.arenaHome()==null)m.setArenaHome(m.blockPosition());")
    s=rep(s,"Run r=ACTIVE.computeIfAbsent(m.getUUID(),k->new Run(m,owner));","Run r=ACTIVE.computeIfAbsent(m.getUUID(),k->new Run(m,owner));")
    s=rep(s,"if(p.isAlive()&&!p.isSpectator()){double d=m.distanceToSqr(p);","if(p.isAlive()&&!p.isSpectator()&&p.blockPosition().distSqr(m.arenaHome())<(r.id==7?40*40:30*30)){double d=m.distanceToSqr(p);")
    # Keep the boss anchored in its own arena; reset combat and return if all players leave.
    s=rep(s,"if(target==null){m.fighting(false);m.motion(0);m.setDeltaMovement(Vec3.ZERO);r.windup=r.recovery=r.wave=r.echo=0;r.cooldown=25;return;}","""if(target==null){
   m.fighting(false);m.motion(0);m.setDeltaMovement(Vec3.ZERO);r.windup=r.recovery=r.wave=r.echo=0;r.cooldown=25;
   Vec3 home=Vec3.atBottomCenterOf(m.arenaHome());if(m.position().distanceToSqr(home)>4)m.move(MoverType.SELF,home.subtract(m.position()).normalize().scale(.24));
   return;
  }
  if(m.blockPosition().distSqr(m.arenaHome())>(r.id==7?32*32:23*23)){
   Vec3 home=Vec3.atBottomCenterOf(m.arenaHome());m.move(MoverType.SELF,home.subtract(m.position()).normalize().scale(.35));r.windup=r.recovery=r.wave=0;m.motion(5);return;
  }""")
    # Template-created bosses have no summoner; award the killer normally.
    s=rep(s,"if(p!=killer&&!p.getUUID().equals(owner))continue;","if(p!=killer)continue;")
    return s
edit("Bosses.java",boss)
def entity(s):
    s=rep(s,"    public FrontierBoss(EntityType<? extends Monster> type,Level world)",'''    private net.minecraft.core.BlockPos arenaHome;
    net.minecraft.core.BlockPos arenaHome(){return arenaHome;}
    void setArenaHome(net.minecraft.core.BlockPos p){arenaHome=p.immutable();}
    @Override public void addAdditionalSaveData(net.minecraft.nbt.CompoundTag n){super.addAdditionalSaveData(n);if(arenaHome!=null)n.putLong("ArenaHome",arenaHome.asLong());}
    @Override public void readAdditionalSaveData(net.minecraft.nbt.CompoundTag n){super.readAdditionalSaveData(n);if(n.contains("ArenaHome"))arenaHome=net.minecraft.core.BlockPos.of(n.getLong("ArenaHome"));}
    public FrontierBoss(EntityType<? extends Monster> type,Level world)''')
    return s
edit("FrontierBoss.java",entity)
def items(s):
    s=rep(s,'if(Bosses.summon(s,boss)&&!p.isCreative())st.shrink(1);','ArenaLocator.guide(s,boss,st);')
    s=rep(s,'lines.add(Component.literal("Summons "+Expansion.BOSSES[boss]+" • Level "+Expansion.BOSS_LEVEL[boss]).withStyle(ChatFormatting.GOLD));lines.add(Component.literal("Use deliberately in the matching habitat."));','lines.add(Component.literal("Locates "+ArenaLocator.NAMES[boss]).withStyle(ChatFormatting.GOLD));lines.add(Component.literal("Right click • reusable • "+ArenaLocator.HABITATS[boss]));')
    return s
edit("FrontierItem.java",items)
edit("CatchRewards.java",lambda s:rep(s,'if(e.getEntity() instanceof ServerPlayer p)SpecialFishing.tick(p);','if(e.getEntity() instanceof ServerPlayer p){SpecialFishing.tick(p);ArenaLocator.tick(p);}'))
# Add arena names to the old safe loaded-chunk-only command (no generation).
edit("StructureSearch.java",lambda s:rep(s,'"temple_of_the_seven_seas");','"temple_of_the_seven_seas","river_guardian_grove","phantom_shipyard","frostjaw_glacier","drowned_king_palace","magma_forge","void_angler_vault","timekeeper_citadel","leviathan_throne");').replace('if(id.equals("astral_observatory")?!w.dimension().equals(Level.END):!w.dimension().equals(Level.OVERWORLD))','if(id.equals("magma_forge")?!w.dimension().equals(Level.NETHER):(id.equals("astral_observatory")||id.equals("void_angler_vault"))?!w.dimension().equals(Level.END):!w.dimension().equals(Level.OVERWORLD))').replace('id.equals("astral_observatory")?"The Astral Observatory generates in the End.":"This structure generates in the Overworld."','"This structure generates in a different dimension."'))
lang=RES/"assets/fishingfrontier/lang/en_us.json";d=json.loads(lang.read_text())
for id,name in zip(["mossy_idol","cursed_anchor","frozen_relic","abyssal_sigil","molten_heart","astral_pearl","broken_hourglass","heart_of_the_seven_seas"],["Riverbound Idol","Phantom Compass","Frostbound Crystal","Abyssal Sigil","Ember Heart","Astral Pearl","Temporal Hourglass","Heart of the Seven Seas"]):
    d["item.fishingfrontier."+id]=name
lang.write_text(json.dumps(d,indent=2))
# No prerequisite boss levels for an arena encounter. Preserve the final relic
# recipe from prior boss drops, but natural arena discovery is always possible.
edit("FrontierClient.java",lambda s:s.replace('txt(g,"Lv. "+Expansion.BOSS_LEVEL[i],x+w-56,yy,MUTED);','txt(g,"Arena",x+w-56,yy,MUTED);'))
for p in J.glob("*.java"):
    assert "Bosses.summon(" not in p.read_text(),p.name
g=ROOT/"build.gradle";g.write_text(rep(g.read_text(),"version = '0.5.0'","version = '0.6.0'"))
t=RES/"META-INF/neoforge.mods.toml";t.write_text(rep(t.read_text(),'version="0.5.0"','version="0.6.0"'))
print("Removed relic summoning, enabled native arena encounters and reusable directional relic trails.")
