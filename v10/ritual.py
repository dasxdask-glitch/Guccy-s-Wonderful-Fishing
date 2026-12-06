from pathlib import Path
import nbtlib
from nbtlib import Compound,List,Int,String
ROOT=Path("FishingFrontier-Expanded-source")
J=ROOT/"src/main/java/dev/fishingfrontier"
RES=ROOT/"src/main/resources/data/fishingfrontier"
ids=["river_guardian_grove","phantom_shipyard","frostjaw_glacier","drowned_king_palace","magma_forge","void_angler_vault","timekeeper_citadel","leviathan_throne"]
for id in ids:
 p=RES/"structure"/(id+".nbt");n=nbtlib.load(p,gzipped=True)
 size=[int(v) for v in n["size"]];x,z=size[0]//2,size[2]//2
 n["entities"]=List[Compound]([])
 # Physical marker at y=0 is retained for the generation smoke test.
 # The visible ritual block at y=1 is part of the central floor.
 state=len(n["palette"]);n["palette"].append(Compound({"Name":String("minecraft:chiseled_deepslate")}))
 pos=[x,1,z]
 for b in n["blocks"]:
  if [int(v) for v in b["pos"]]==pos:
   b["state"]=Int(state);b.pop("nbt",None);break
 else:n["blocks"].append(Compound({"pos":List[Int](pos),"state":Int(state)}))
 n.save(p,gzipped=True)
(J/"ArenaRitual.java").write_text('''package dev.fishingfrontier;
import java.util.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.datafix.DataFixTypes;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

@EventBusSubscriber(modid=FishingFrontier.ID)
public final class ArenaRitual {
 static final String[] MATERIALS={"fish_scales","golden_scale","frozen_crystal","abyssal_pearl","molten_core","celestial_fragment","golden_scale","leviathan_scale"};
 static final int[] COST={3,3,3,3,3,4,5,4};
 record Key(ServerLevel world,BlockPos pos){}
 record Ritual(ServerLevel world,BlockPos pos,UUID player,int id,int ticks){}
 static final Map<Key,Ritual> PENDING=new HashMap<>();
 static final class Ledger extends SavedData{
  final Set<String> used=new HashSet<>();
  static Ledger read(CompoundTag tag,HolderLookup.Provider provider){Ledger l=new Ledger();for(var v:tag.getList("Used",8))l.used.add(v.getAsString());return l;}
  @Override public CompoundTag save(CompoundTag tag,HolderLookup.Provider provider){ListTag list=new ListTag();for(String v:used)list.add(StringTag.valueOf(v));tag.put("Used",list);return tag;}
 }
 static Ledger ledger(ServerLevel w){return w.getDataStorage().computeIfAbsent(new SavedData.Factory<>(Ledger::new,Ledger::read,DataFixTypes.LEVEL),"fishingfrontier_rituals");}
 static String key(BlockPos p,int id){return id+":"+p.asLong();}
 static boolean altar(Level w,BlockPos pos){
  return w.getBlockState(pos).is(Blocks.CHISELED_DEEPSLATE)&&w.getBlockState(pos.below()).is(Blocks.LODESTONE);
 }
 // Look at existing starts only. A matching actual arena is mandatory.
 static int arena(ServerLevel w,BlockPos pos){
  var registry=w.registryAccess().registryOrThrow(Registries.STRUCTURE);
  ChunkPos c=new ChunkPos(pos);
  for(int id=0;id<ArenaLocator.IDS.length;id++){
   var structure=registry.get(ResourceLocation.fromNamespaceAndPath(FishingFrontier.ID,ArenaLocator.IDS[id]));
   if(structure==null)continue;
   for(int z=-3;z<=3;z++)for(int x=-3;x<=3;x++){
    var chunk=w.getChunkSource().getChunkNow(c.x+x,c.z+z);if(chunk==null)continue;
    var start=chunk.getStartForStructure(structure);if(start==null||!start.isValid())continue;
    var b=start.getBoundingBox();
    if(pos.equals(new BlockPos(b.getCenter().getX(),b.minY()+1,b.getCenter().getZ())))return id;
   }
  }
  return -1;
 }
 @SubscribeEvent public static void interact(PlayerInteractEvent.RightClickBlock e){
  if(!altar(e.getLevel(),e.getPos()))return;
  ItemStack stack=e.getItemStack();
  if(!(stack.getItem() instanceof FrontierItem relic))return;
  int id=Expansion.index(Expansion.RELICS,relic.id);if(id<0)return;
  e.setCanceled(true);e.setCancellationResult(InteractionResult.SUCCESS);
  if(!(e.getEntity() instanceof ServerPlayer p))return;
  ServerLevel w=(ServerLevel)p.level();BlockPos pos=e.getPos().immutable();
  int actual=arena(w,pos);
  if(actual!=id){say(p,actual<0?"This altar is not part of a registered arena.":"This altar requires "+Expansion.title(Expansion.RELICS[actual])+".");return;}
  if(ledger(w).used.contains(key(pos,id))){say(p,"This arena's ritual has already been completed.");return;}
  if(PENDING.containsKey(new Key(w,pos))){say(p,"The ritual is already in progress.");return;}
  if(!w.getEntitiesOfClass(FrontierBoss.class,new AABB(pos).inflate(36),m->m.isAlive()&&m.variant()==id).isEmpty()){say(p,"This arena already has an active guardian.");return;}
  if(!p.isCreative()&&ForgedGear.count(p,FishingFrontier.item(MATERIALS[id]))<COST[id]){
   say(p,"Ritual offering: "+COST[id]+" x "+Expansion.title(MATERIALS[id])+". Keep the offering in your inventory.");return;
  }
  PENDING.put(new Key(w,pos),new Ritual(w,pos,p.getUUID(),id,0));
  say(p,"The altar is awakening. Remain near it for the ritual.");
  w.playSound(null,pos,SoundEvents.BEACON_ACTIVATE,SoundSource.BLOCKS,1f,.75f);
 }
 static void say(ServerPlayer p,String s){p.displayClientMessage(Component.literal(s),true);}
 @SubscribeEvent public static void tick(ServerTickEvent.Post e){
  if(PENDING.isEmpty())return;
  var iterator=PENDING.entrySet().iterator();
  while(iterator.hasNext()){
   var entry=iterator.next();Ritual r=entry.getValue();
   ServerPlayer p=e.getServer().getPlayerList().getPlayer(r.player());
   ServerLevel w=r.world();BlockPos pos=r.pos();int age=r.ticks()+1,id=r.id();
   if(p==null||p.level()!=w||!p.isAlive()||p.isSpectator()||p.distanceToSqr(pos.getX()+.5,pos.getY()+.5,pos.getZ()+.5)>16*16||!w.hasChunkAt(pos)||!altar(w,pos)){
    if(p!=null)say(p,"Ritual interrupted. No offering consumed.");iterator.remove();continue;
   }
   if(age%3==0){
    double radius=4.0-age/24.0;
    for(int k=0;k<16;k++){
     double a=k*Math.PI/8+age*.13;
     w.sendParticles(ParticleTypes.ENCHANT,pos.getX()+.5+Math.cos(a)*radius,pos.getY()+1.1+age*.012,pos.getZ()+.5+Math.sin(a)*radius,1,0,0,0,0);
    }
    w.sendParticles(ParticleTypes.END_ROD,pos.getX()+.5,pos.getY()+1.4,pos.getZ()+.5,4,.35,.55,.35,.015);
   }
   if(age%15==0)w.playSound(null,pos,FrontierBoss.voice(id,1),SoundSource.HOSTILE,.65f,.7f+age*.008f);
   if(age<70){entry.setValue(new Ritual(w,pos,r.player(),id,age));continue;}
   iterator.remove();
   if(ledger(w).used.contains(key(pos,id)))continue;
   Item material=FishingFrontier.item(MATERIALS[id]);
   if(!p.isCreative()&&ForgedGear.count(p,material)<COST[id]){say(p,"The offering is missing. Ritual cancelled.");continue;}
   FrontierBoss mob=FrontierBoss.BOSSES.get(id).get().create(w);if(mob==null){say(p,"The boss could not be created.");continue;}
   mob.moveTo(pos.getX()+.5,pos.getY()+1.05,pos.getZ()+.5,0,0);
   if(!w.noCollision(mob)){mob.moveTo(pos.getX()+.5,pos.getY()+3,pos.getZ()+.5,0,0);if(!w.noCollision(mob)){say(p,"Clear the area around the altar first.");continue;}}
   mob.addTag("ff_arena");mob.addTag("ff_owner_"+p.getUUID());mob.setArenaHome(mob.blockPosition());mob.setHealth(mob.getMaxHealth());
   mob.setCustomName(Component.literal(Expansion.BOSSES[id]));mob.setCustomNameVisible(true);
   if(!w.addFreshEntity(mob)){say(p,"The boss could not enter the world.");continue;}
   if(!p.isCreative()){
    int remaining=COST[id];
    for(int i=0;i<36&&remaining>0;i++){ItemStack st=p.getInventory().getItem(i);if(st.is(material)){int n=Math.min(remaining,st.getCount());st.shrink(n);remaining-=n;}}
    p.getInventory().setChanged();
   }
   Ledger l=ledger(w);l.used.add(key(pos,id));l.setDirty();
   w.setBlockAndUpdate(pos,Blocks.CRYING_OBSIDIAN.defaultBlockState());
   w.sendParticles(ParticleTypes.FLASH,pos.getX()+.5,pos.getY()+2,pos.getZ()+.5,2,.1,.1,.1,0);
   w.playSound(null,pos,FrontierBoss.voice(id,3),SoundSource.HOSTILE,1.3f,1);
   say(p,Expansion.BOSSES[id]+" has awakened!");
  }
 }
}
''',encoding="utf-8")
p=J/"Bosses.java";s=p.read_text()
a="if(p.isAlive()&&!p.isSpectator()&&p.blockPosition().distSqr(m.arenaHome())"
assert a in s
s=s.replace(a,"if(p.isAlive()&&!p.isSpectator()&&!p.isCreative()&&p.blockPosition().distSqr(m.arenaHome())",1)
# Clear any earlier targeted AI references when all survival/adventure players leave.
s=s.replace("if(target==null){","if(target==null){m.setTarget(null);",1)
p.write_text(s)
p=J/"FrontierItem.java";s=p.read_text()
a='lines.add(Component.literal("Right click • reusable • "+ArenaLocator.HABITATS[boss]));'
assert a in s
s=s.replace(a,a+'lines.add(Component.literal("At the central altar: use relic + "+ArenaRitual.COST[boss]+" "+Expansion.title(ArenaRitual.MATERIALS[boss])+".").withStyle(ChatFormatting.AQUA));',1)
p.write_text(s)
print("Replaced all pre-placed bosses with arena-bound offering rituals. Creative players are excluded from targeting.")
