from pathlib import Path
import json
B=Path("FrontierBosses-source");J=B/"src/main/java/dev/frontierbosses";A=B/"src/main/resources/assets/frontierbosses"
def rep(s,a,b):
 assert a in s,a
 return s.replace(a,b,1)
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2))
# Each boss gets one actual vanilla-compatible ranged weapon plus a utility relic.
# Sneaking and using the weapon triggers its active power; ordinary use retains
# vanilla draw, ammunition, charge, throw, enchantment and durability mechanics.
gear=[
("riverbound_bow","Riverbound Bow","bow","Water Breathing and Dolphin's Grace for 15 seconds."),
("riverguard_ward","Riverguard Ward","relic","Resistance I for 10 seconds."),
("phantom_crossbow","Phantom Crossbow","crossbow","Reveal nearby hostile mobs with Glowing for 12 seconds."),
("spectral_anchor","Spectral Anchor","relic","Slow nearby hostile mobs for 6 seconds."),
("glacier_trident","Glacier Trident","trident","Slow nearby hostile mobs for 8 seconds."),
("frostheart","Frostheart","relic","Absorption I for 15 seconds and Speed I for 8 seconds."),
("royal_tide_trident","Royal Tide Trident","trident","Conduit Power and Dolphin's Grace for 20 seconds."),
("tidal_scepter","Tidal Scepter","relic","Repel nearby hostile mobs and briefly slow them."),
("ember_crossbow","Ember Crossbow","crossbow","Ignite nearby hostile mobs for 5 seconds."),
("forge_heart","Forge Heart","relic","Fire Resistance for 25 seconds."),
("void_bow","Void Bow","bow","Briefly levitate nearby hostile mobs."),
("rift_pearl","Rift Pearl","relic","Slow Falling and Speed I for 15 seconds."),
("chronos_crossbow","Chronos Crossbow","crossbow","Slow nearby hostile mobs for 8 seconds."),
("timeglass","Timeglass","relic","Haste II for 20 seconds."),
("leviathan_trident","Leviathan Trident","trident","A tidal pulse damages and pushes nearby hostile mobs."),
("seven_seas_scepter","Seven Seas Scepter","relic","Resistance I and Regeneration I for 12 seconds.")]
names=[x[0] for x in gear]
(J/"BossGear.java").write_text('''package dev.frontierbosses;
import java.util.*;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.*;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

final class BossGear {
 static final String[] IDS={'''+",".join(json.dumps(x) for x in names)+'''};
 static final String[] NOTES={'''+",".join(json.dumps(x[3]) for x in gear)+'''};
 static final String[] TYPES={'''+",".join(json.dumps(x[2]) for x in gear)+'''};
 static void register(){
  for(int i=0;i<IDS.length;i++){
   final int index=i;
   FrontierBosses.CONTENT.put(IDS[i],FrontierBosses.ITEMS.register(IDS[i],()->create(index)));
  }
 }
 static Item create(int i){
  return switch(TYPES[i]){
   case "bow"->new RelicBow(i);
   case "crossbow"->new RelicCrossbow(i);
   case "trident"->new RelicTrident(i);
   default->new Utility(i);
  };
 }
 static void tooltip(int i,List<Component> lines){
  lines.add(Component.literal("Reward from "+Expansion.BOSSES[i/2]).withStyle(ChatFormatting.GOLD));
  lines.add(Component.literal((i%2==0?"Sneak + right-click: ":"Right-click: ")+NOTES[i]).withStyle(ChatFormatting.AQUA));
  lines.add(Component.literal("Shared 90-second gear ability cooldown.").withStyle(ChatFormatting.GRAY));
 }
 static InteractionResultHolder<ItemStack> activate(int i,Level level,Player player,InteractionHand hand){
  ItemStack st=player.getItemInHand(hand);
  if(player instanceof ServerPlayer p&&level instanceof ServerLevel w){
   if(p.isSpectator())return InteractionResultHolder.fail(st);
   long now=w.getServer().overworld().getGameTime();
   long remaining=p.getPersistentData().getLong("frontierbosses_gear_ready")-now;
   if(remaining>0){p.displayClientMessage(Component.literal("Ability ready in "+((remaining+19)/20)+"s."),true);return InteractionResultHolder.fail(st);}
   p.getPersistentData().putLong("frontierbosses_gear_ready",now+1800);
   switch(i){
    case 0->{p.addEffect(new MobEffectInstance(MobEffects.WATER_BREATHING,300));p.addEffect(new MobEffectInstance(MobEffects.DOLPHINS_GRACE,300));}
    case 1->p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE,200));
    case 2->{for(Monster m:near(p,w,16))m.addEffect(new MobEffectInstance(MobEffects.GLOWING,240));}
    case 3->{for(Monster m:near(p,w,7))m.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN,120,0));}
    case 4->{for(Monster m:near(p,w,8))m.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN,160,1));}
    case 5->{p.addEffect(new MobEffectInstance(MobEffects.ABSORPTION,300));p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED,160));}
    case 6->{p.addEffect(new MobEffectInstance(MobEffects.CONDUIT_POWER,400));p.addEffect(new MobEffectInstance(MobEffects.DOLPHINS_GRACE,400));}
    case 7->{for(Monster m:near(p,w,7)){push(p,m,.9);m.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN,60));}}
    case 8->{for(Monster m:near(p,w,8))m.setRemainingFireTicks(100);}
    case 9->p.addEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE,500));
    case 10->{for(Monster m:near(p,w,7))m.addEffect(new MobEffectInstance(MobEffects.LEVITATION,35,0));}
    case 11->{p.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING,300));p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED,300));}
    case 12->{for(Monster m:near(p,w,9))m.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN,160,1));}
    case 13->p.addEffect(new MobEffectInstance(MobEffects.DIG_SPEED,400,1));
    case 14->{for(Monster m:near(p,w,8)){m.hurt(w.damageSources().playerAttack(p),10f);push(p,m,.7);}}
    case 15->{p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE,240));p.addEffect(new MobEffectInstance(MobEffects.REGENERATION,240));}
   }
   w.sendParticles(Bosses.particle(i/2),p.getX(),p.getY()+.8,p.getZ(),16,.6,.4,.6,.04);
   w.playSound(null,p.blockPosition(),SoundEvents.AMETHYST_BLOCK_CHIME,SoundSource.PLAYERS,.8f,.9f);
   p.displayClientMessage(Component.literal(NOTES[i]).withStyle(ChatFormatting.AQUA),true);
  }
  return InteractionResultHolder.sidedSuccess(st,level.isClientSide());
 }
 static List<Monster> near(ServerPlayer p,ServerLevel w,double range){
  return w.getEntitiesOfClass(Monster.class,p.getBoundingBox().inflate(range),m->m.isAlive()&&!(m instanceof FrontierBoss)&&m.distanceToSqr(p)<=range*range&&p.hasLineOfSight(m));
 }
 static void push(Player p,Monster m,double strength){
  Vec3 v=m.position().subtract(p.position());if(v.lengthSqr()<.01)return;v=v.normalize().scale(strength);m.push(v.x,.1,v.z);
 }
 static final class RelicBow extends BowItem {
  final int i;RelicBow(int i){super(new Item.Properties().durability(768));this.i=i;}
  @Override public InteractionResultHolder<ItemStack> use(Level w,Player p,InteractionHand h){return p.isShiftKeyDown()?activate(i,w,p,h):super.use(w,p,h);}
  @Override public void appendHoverText(ItemStack s,TooltipContext c,List<Component> lines,TooltipFlag f){super.appendHoverText(s,c,lines,f);tooltip(i,lines);}
 }
 static final class RelicCrossbow extends CrossbowItem {
  final int i;RelicCrossbow(int i){super(new Item.Properties().durability(850));this.i=i;}
  @Override public InteractionResultHolder<ItemStack> use(Level w,Player p,InteractionHand h){return p.isShiftKeyDown()?activate(i,w,p,h):super.use(w,p,h);}
  @Override public void appendHoverText(ItemStack s,TooltipContext c,List<Component> lines,TooltipFlag f){super.appendHoverText(s,c,lines,f);tooltip(i,lines);}
 }
 static final class RelicTrident extends TridentItem {
  final int i;RelicTrident(int i){super(new Item.Properties().durability(900).attributes(TridentItem.createAttributes()));this.i=i;}
  @Override public InteractionResultHolder<ItemStack> use(Level w,Player p,InteractionHand h){return p.isShiftKeyDown()?activate(i,w,p,h):super.use(w,p,h);}
  @Override public void appendHoverText(ItemStack s,TooltipContext c,List<Component> lines,TooltipFlag f){super.appendHoverText(s,c,lines,f);tooltip(i,lines);}
 }
 static final class Utility extends Item {
  final int i;Utility(int i){super(new Item.Properties().stacksTo(1));this.i=i;}
  @Override public InteractionResultHolder<ItemStack> use(Level w,Player p,InteractionHand h){return activate(i,w,p,h);}
  @Override public void appendHoverText(ItemStack s,TooltipContext c,List<Component> lines,TooltipFlag f){tooltip(i,lines);}
 }
}
''')
p=J/"FrontierBosses.java";s=p.read_text();s=rep(s,'TABS.register("main",','BossGear.register();\n  TABS.register("main",');p.write_text(s)
# Victory loot is saved independently of the ritual awakening ledger. A
# queued reward survives restart or a temporarily unloaded central chunk.
(J/"VictoryLoot.java").write_text('''package dev.frontierbosses;
import java.util.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.item.*;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.ChestBlock;
import net.minecraft.world.level.block.entity.ChestBlockEntity;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
@EventBusSubscriber(modid=FrontierBosses.ID)
public final class VictoryLoot {
 static BlockPos altar(FrontierBoss m,ServerLevel w){
  if(m.ritualAltar()!=null)return m.ritualAltar();
  BlockPos home=m.arenaHome();if(home==null||!w.hasChunkAt(home))return null;
  for(int i=0;i<=5;i++){
   BlockPos p=home.below(i);
   if(w.getBlockState(p.below()).is(Blocks.LODESTONE)&&ArenaRitual.ledger(w).used.contains(ArenaRitual.key(p,m.variant())))return p;
  }
  return null;
 }
 static boolean defeat(ServerLevel w,FrontierBoss m){
  int id=m.variant();BlockPos pos=altar(m,w);if(pos==null)return false;
  ArenaRitual.Ledger ledger=ArenaRitual.ledger(w);String key=ArenaRitual.key(pos,id);
  if(!ledger.used.contains(key)||!ledger.defeated.add(key))return false;
  ledger.pendingRewards.add(key);ledger.setDirty();
  if(place(w,pos,id)){ledger.pendingRewards.remove(key);ledger.setDirty();}
  return true;
 }
 @SubscribeEvent public static void noDrops(LivingDropsEvent e){
  if(e.getEntity() instanceof FrontierBoss)e.setCanceled(true);
 }
 @SubscribeEvent public static void tick(ServerTickEvent.Post e){
  for(ServerLevel w:e.getServer().getAllLevels()){
   if(w.getGameTime()%20!=0)continue;
   ArenaRitual.Ledger l=ArenaRitual.ledger(w);
   var it=l.pendingRewards.iterator();int checked=0;
   while(it.hasNext()&&checked++<32){
    String key=it.next();String[] parts=key.split(":",2);
    int id=Integer.parseInt(parts[0]);BlockPos pos=BlockPos.of(Long.parseLong(parts[1]));
    if(w.hasChunkAt(pos)&&place(w,pos,id)){it.remove();l.setDirty();}
   }
  }
 }
 static Component name(int id){return Component.literal("Victory Cache: "+Expansion.BOSSES[id]);}
 static boolean place(ServerLevel w,BlockPos altar,int id){
  if(!w.hasChunkAt(altar))return false;
  BlockPos center=altar.above(),pos=center;
  // Do not overwrite another container or a player's block. The altar
  // itself is the fallback if the normal chest spot is obstructed.
  if(w.getBlockEntity(pos) instanceof ChestBlockEntity old&&old.getName().getString().equals(name(id).getString()))return true;
  if(!w.getBlockState(pos).canBeReplaced()){
   if(w.getBlockState(altar).is(Blocks.CRYING_OBSIDIAN))pos=altar;
   else return false;
  }
  boolean water=w.getFluidState(pos).is(FluidTags.WATER);
  if(!w.setBlockAndUpdate(pos,Blocks.CHEST.defaultBlockState().setValue(ChestBlock.WATERLOGGED,water)))return false;
  if(!(w.getBlockEntity(pos) instanceof ChestBlockEntity chest))return false;
  ItemStack namedChest=new ItemStack(Items.CHEST);
  namedChest.set(net.minecraft.core.component.DataComponents.CUSTOM_NAME,name(id));
  chest.applyComponentsFromItemStack(namedChest);
  List<ItemStack> loot=rewards(id,new Random(w.getSeed()^altar.asLong()^id));
  // Distribute stacks across the 27 slots, without overwriting existing loot.
  List<Integer> slots=new ArrayList<>();for(int i=0;i<27;i++)slots.add(i);
  Collections.shuffle(slots,new Random(w.getSeed()+altar.asLong()));
  for(int i=0;i<loot.size()&&i<slots.size();i++)chest.setItem(slots.get(i),loot.get(i));
  chest.setChanged();
  w.sendParticles(ParticleTypes.END_ROD,pos.getX()+.5,pos.getY()+1,pos.getZ()+.5,20,.55,.65,.55,.025);
  w.sendParticles(Bosses.particle(id),pos.getX()+.5,pos.getY()+.7,pos.getZ()+.5,12,.45,.45,.45,.04);
  w.playSound(null,pos,SoundEvents.PLAYER_LEVELUP,SoundSource.BLOCKS,.8f,1f);
  return true;
 }
 static void add(List<ItemStack> out,Item item,int count){out.add(new ItemStack(item,count));}
 static List<ItemStack> rewards(int id,Random rng){
  List<ItemStack> a=new ArrayList<>();
  add(a,FrontierBosses.item(Expansion.DROPS[id]),1);
  add(a,FrontierBosses.item(BossGear.IDS[id*2]),1);
  add(a,FrontierBosses.item(BossGear.IDS[id*2+1]),1);
  if(id==7)add(a,FrontierBosses.item("leviathan_scale"),1);
  add(a,Items.EXPERIENCE_BOTTLE,4+id*2+rng.nextInt(5));
  add(a,Items.IRON_INGOT,4+id+rng.nextInt(4));
  add(a,Items.GOLD_INGOT,2+id+rng.nextInt(3));
  if(id>=1)add(a,Items.DIAMOND,1+id/2+rng.nextInt(2));
  if(id>=4)add(a,Items.NETHERITE_SCRAP,1+(id>=7?1:0));
  switch(id){
   case 0->{add(a,Items.PRISMARINE_SHARD,8+rng.nextInt(5));add(a,Items.EMERALD,3);}
   case 1->{add(a,Items.NAUTILUS_SHELL,2);add(a,Items.EMERALD,4);}
   case 2->{add(a,Items.PACKED_ICE,12);add(a,Items.GOLDEN_APPLE,1);}
   case 3->{add(a,Items.PRISMARINE_CRYSTALS,10);add(a,Items.HEART_OF_THE_SEA,1);}
   case 4->{add(a,Items.BLAZE_ROD,6);add(a,Items.GOLDEN_APPLE,2);}
   case 5->{add(a,Items.ENDER_PEARL,12);add(a,Items.SHULKER_SHELL,2);}
   case 6->{add(a,Items.AMETHYST_SHARD,12);add(a,Items.TOTEM_OF_UNDYING,1);}
   case 7->{add(a,Items.HEART_OF_THE_SEA,1);add(a,Items.ENCHANTED_GOLDEN_APPLE,1);}
  }
  return a;
 }
}
''')
# Use actual chest generation in the smoke world, and verify a second
# victory does not refill the chest and compass filtering sees completion.
p=J/"WorldgenSmoke.java";s=p.read_text()
s=rep(s,'if(found!=null){job.release();finished=true;','''if(found!=null){
   BlockPosCompat unused=null;
   job.release();
   var altar=found.pos().below();
   var mob=FrontierBoss.BOSSES.get(1).get().create(w);
   if(mob==null){fail(server,"Victory boss construction failed");return;}
   mob.setRitualAltar(altar);mob.setArenaHome(found.pos());
   var ledger=ArenaRitual.ledger(w);ledger.used.add(ArenaRitual.key(altar,1));ledger.setDirty();
   w.setBlockAndUpdate(altar,net.minecraft.world.level.block.Blocks.CRYING_OBSIDIAN.defaultBlockState());
   if(!VictoryLoot.defeat(w,mob)||VictoryLoot.defeat(w,mob)||!ArenaLocator.defeated(job,found.pos())){
    fail(server,"Victory ledger or duplicate prevention failed");return;
   }
   if(!(w.getBlockEntity(found.pos()) instanceof net.minecraft.world.level.block.entity.ChestBlockEntity chest)||chest.isEmpty()){
    fail(server,"Victory chest did not generate");return;
   }
   boolean gear=false;for(int slot=0;slot<chest.getContainerSize();slot++)if(chest.getItem(slot).is(FrontierBosses.item(BossGear.IDS[2])))gear=true;
   if(!gear){fail(server,"Unique boss gear missing from chest");return;}
   mob.discard();System.out.println("FRONTIER_VICTORY_CACHE_PASS");
   finished=true;'''.replace("   BlockPosCompat unused=null;\n",""))
p.write_text(s)
# Localized item names, distinct handcrafted icons and models.
from PIL import Image,ImageDraw
langp=A/"lang/en_us.json";lang=json.loads(langp.read_text())
palettes=[("203e34","569b75","a9e3aa"),("293e52","6989a0","b6e2ec"),("2b526f","79bed9","e0f6ff"),("244d65","429caf","95e8dd"),("602a24","c15830","ffcf70"),("302244","7454a5","d6b3f2"),("5f4729","c49748","ffe4a3"),("244554","639fb0","fae2a2")]
def rgb(h):return tuple(bytes.fromhex(h))
def shade(c,f):return tuple(round(min(255,max(0,x*f))) for x in c)
def icon(i,kind):
 a,b,c=map(rgb,palettes[i//2]);o=shade(a,.45)
 im=Image.new("RGBA",(32,32));d=ImageDraw.Draw(im)
 def ln(points,color,width=1):d.line(points,fill=(*color,255),width=width)
 def po(points,color):d.polygon(points,fill=(*color,255))
 def ellipse(box,color):d.ellipse(box,fill=(*color,255))
 if kind=="bow":
  pts=[(5,2),(15,3),(23,8),(28,16),(26,24),(20,30)]
  ln(pts,o,6);ln(pts,b,4);ln([(5,2),(15,3),(23,8),(28,16),(26,24),(20,30)],c,1)
  ln([(5,3),(13,16),(20,29)],shade(c,.84),1)
  po([(25,12),(30,16),(25,20),(20,16)],o);po([(25,14),(28,16),(25,18),(22,16)],c)
 elif kind=="crossbow":
  ln([(4,29),(25,8)],o,6);ln([(5,28),(25,8)],a,4);ln([(6,27),(25,8)],b,2)
  pts=[(2,7),(9,3),(17,5),(26,14),(29,22),(25,29)]
  ln(pts,o,5);ln(pts,b,3);ln([(3,7),(9,4),(17,6),(26,14),(29,22),(25,28)],c)
  ln([(3,8),(18,15),(24,28)],shade(c,.9));po([(17,11),(22,15),(17,19),(12,15)],o);po([(17,13),(20,15),(17,17),(14,15)],c)
 elif kind=="trident":
  ln([(3,29),(22,10)],o,5);ln([(4,28),(22,10)],b,3);ln([(5,27),(22,10)],c)
  for pts in [[(14,11),(15,4),(19,1),(18,7),(21,10)],[(22,10),(25,1),(27,0),(26,7),(25,12)],[(25,12),(30,8),(31,5),(31,12),(27,17)]]:
   po(pts,o)
   ln(pts[1:4],b,2)
  po([(19,10),(23,8),(27,12),(23,16)],c)
 else:
  if i in (3,7,15):
   ln([(4,29),(21,9)],o,5);ln([(5,28),(21,9)],b,3);ln([(6,27),(21,9)],c)
   po([(21,1),(29,5),(31,13),(24,20),(16,17),(12,9)],o);po([(21,3),(27,6),(29,12),(24,17),(17,15),(15,9)],b)
   po([(21,5),(26,9),(22,15),(18,10)],c)
  elif i==13:
   po([(6,2),(26,2),(26,7),(19,15),(26,24),(26,29),(6,29),(6,24),(13,15),(6,7)],o)
   po([(8,5),(24,5),(17,14),(17,17),(24,26),(8,26),(15,17),(15,14)],b)
   ln([(10,6),(22,6)],c,2);po([(12,23),(16,18),(20,23)],c)
  else:
   po([(16,1),(27,7),(30,16),(25,27),(16,31),(6,27),(2,16),(5,7)],o)
   po([(16,3),(25,9),(27,16),(23,25),(16,28),(8,25),(5,16),(7,9)],b)
   po([(16,6),(23,15),(16,25),(9,15)],a);po([(16,8),(20,15),(16,22),(12,15)],c)
   ln([(8,10),(13,5),(18,5)],c)
 return im
for i,(id,title,kind,note) in enumerate(gear):
 lang["item.frontierbosses."+id]=title
 path=A/"textures/item"/(id+".png");icon(i,kind).save(path)
 # The models are independent original sprites. Native projectile models
 # and hand animations remain vanilla; the item is still a real BowItem etc.
 write(A/"models/item"/(id+".json"),{"parent":"minecraft:item/handheld" if kind!="relic" else "minecraft:item/generated","textures":{"layer0":"frontierbosses:item/"+id}})
write(langp,lang)
# Include the custom weapons in vanilla enchantment support tags.
tagroot=B/"src/main/resources/data/minecraft/tags/item/enchantable"
for kind in ("bow","crossbow","trident"):
 write(tagroot/(kind+".json"),{"replace":False,"values":["frontierbosses:"+id for id,title,k,note in gear if k==kind]})
write(tagroot/"durability.json",{"replace":False,"values":["frontierbosses:"+id for id,title,k,note in gear if k!="relic"]})
# Generate the actual final reward art contact sheet from the packaged PNGs.
sheet=Image.new("RGB",(8*112,2*96),(180,180,180));d=ImageDraw.Draw(sheet)
for i,(id,title,kind,note) in enumerate(gear):
 x=i%8*112;y=i//8*96;im=Image.open(A/"textures/item"/(id+".png")).resize((64,64),Image.Resampling.NEAREST);sheet.paste(im,(x+24,y+1),im)
 words=title.split();d.text((x+4,y+67)," ".join(words[:-1]),fill=(30,30,30));d.text((x+4,y+79),words[-1],fill=(30,30,30))
sheet.save("frontier-boss-rewards.png")
p=B/"build.gradle";p.write_text(rep(p.read_text(),"version = '1.1.4'","version = '1.2.0'"))
p=B/"src/main/resources/META-INF/neoforge.mods.toml";p.write_text(rep(p.read_text(),'version="1.1.4"','version="1.2.0"'))
print("Added persistent central victory chests, 16 unique boss gear items with real active abilities and reward sprites.")
