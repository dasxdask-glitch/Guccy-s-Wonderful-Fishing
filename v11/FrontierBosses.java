package dev.frontierbosses;
import java.util.*;
import net.minecraft.core.registries.Registries;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.*;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
@Mod(FrontierBosses.ID)
public final class FrontierBosses {
 public static final String ID="frontierbosses";
 static final DeferredRegister.Items ITEMS=DeferredRegister.createItems(ID);
 static final DeferredRegister<CreativeModeTab> TABS=DeferredRegister.create(Registries.CREATIVE_MODE_TAB,ID);
 static final Map<String,DeferredItem<? extends Item>> CONTENT=new LinkedHashMap<>();
 static {
  for(String id:Expansion.RELICS)CONTENT.put(id,ITEMS.register(id,()->new RelicItem(id)));
  for(String id:Expansion.DROPS)CONTENT.put(id,ITEMS.register(id,()->new Item(new Item.Properties())));
  for(String id:Expansion.TROPHIES)CONTENT.put(id,ITEMS.register(id,()->new Item(new Item.Properties().stacksTo(1))));
  for(String id:new String[]{"leviathan_scale","crown_of_the_seven_seas"})CONTENT.put(id,ITEMS.register(id,()->new Item(new Item.Properties())));
  TABS.register("main",()->CreativeModeTab.builder().title(Component.translatable("itemGroup.frontierbosses")).icon(()->new ItemStack(item("cursed_anchor"))).displayItems((p,o)->CONTENT.values().forEach(x->o.accept(x.get()))).build());
 }
 static Item item(String id){return id.startsWith("minecraft:")?BuiltInRegistries.ITEM.get(ResourceLocation.parse(id)):CONTENT.get(id).get();}
 static int count(ServerPlayer p,Item item){int n=0;for(int i=0;i<36;i++){ItemStack st=p.getInventory().getItem(i);if(st.is(item))n+=st.getCount();}return n;}
 public FrontierBosses(IEventBus bus){
  ITEMS.register(bus);TABS.register(bus);FrontierBoss.register(bus);
  NeoForge.EVENT_BUS.addListener(Bosses::tick);NeoForge.EVENT_BUS.addListener(Bosses::death);
  NeoForge.EVENT_BUS.addListener((PlayerTickEvent.Post e)->{if(e.getEntity() instanceof ServerPlayer p)ArenaLocator.tick(p);});
  NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.RegisterCommandsEvent e)->e.getDispatcher().register(Commands.literal("bosses").then(StructureSearch.command())));
 }
}
