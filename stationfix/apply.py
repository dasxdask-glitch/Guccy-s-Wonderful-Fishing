from pathlib import Path
ROOT=Path("FishingFrontier-Expanded-source")
J=ROOT/"src/main/java/dev/fishingfrontier"
def edit(name,fn):
    p=J/name
    p.write_text(fn(p.read_text(encoding="utf-8")),encoding="utf-8")
def rep(s,a,b):
    if a not in s:raise RuntimeError("Missing station anchor: "+a[:160])
    return s.replace(a,b,1)
(J/"StationAccess.java").write_text('''package dev.fishingfrontier;
import java.util.Map;
import java.util.WeakHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.Level;
import net.minecraft.network.chat.Component;

final class StationAccess {
 record Session(String scope,Level world,BlockPos pos){}
 private static final Map<ServerPlayer,Session> sessions=new WeakHashMap<>();
 static void close(ServerPlayer p){sessions.remove(p);}
 static void journal(ServerPlayer p){sessions.put(p,new Session("journal",p.level(),null));refresh(p);}
 static void station(ServerPlayer p,BlockPos pos,String scope){sessions.put(p,new Session(scope,p.level(),pos.immutable()));refresh(p);}
 static boolean valid(ServerPlayer p,Session s){
  if(s==null||!p.isAlive()||s.world()!=p.level())return false;
  if(s.pos()==null)return s.scope().equals("journal");
  BlockPos pos=s.pos();
  return p.distanceToSqr(pos.getX()+.5,pos.getY()+.5,pos.getZ()+.5)<=64 && p.level().hasChunkAt(pos)
     && p.level().getBlockState(pos).getBlock() instanceof StationBlock block && block.id.equals(s.scope());
 }
 static void refresh(ServerPlayer p){Session s=sessions.get(p);if(valid(p,s))FrontierNetwork.send(p,Journal.snapshot(p)+"|"+s.scope());}
 static void action(ServerPlayer p,String cmd){
  if(cmd.equals("close")){close(p);return;}
  Session s=sessions.get(p);
  if(!valid(p,s)){close(p);p.sendSystemMessage(Component.literal("Open the appropriate workstation first."));return;}
  boolean allowed=switch(s.scope()){
   case "journal"->cmd.matches("perk[0-2]");
   case "fish_market"->cmd.equals("sell")||cmd.matches("buy[0-9]{1,3}");
   case "fishing_quest_board"->cmd.equals("daily")||cmd.equals("weekly")||cmd.equals("collection")||cmd.equals("prestige");
   default->false;
  };
  if(allowed)Journal.action(p,cmd);else p.sendSystemMessage(Component.literal("This workstation does not support that action."));
 }
}
''',encoding="utf-8")
(J/"StationBlock.java").write_text('''package dev.fishingfrontier;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.Level;
import net.minecraft.world.entity.player.Player;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.inventory.CraftingMenu;
import net.minecraft.world.inventory.ContainerLevelAccess;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.core.BlockPos;
import net.minecraft.world.item.ItemStack;
import net.minecraft.network.chat.Component;
public final class StationBlock extends Block {
 static final String[] IDS={"fishermans_workbench","bait_station","fish_market","relic_altar","research_table","fishing_quest_board","fish_processor"};
 final String id;
 StationBlock(String id){super(BlockBehaviour.Properties.of().strength(2.5f));this.id=id;}
 @Override protected InteractionResult useWithoutItem(BlockState state,Level w,BlockPos pos,Player p,BlockHitResult hit){
  if(p instanceof ServerPlayer s){
   StationAccess.close(s);
   switch(id){
    case "fish_processor"->{
     boolean done=false;
     for(int i=0;i<s.getInventory().getContainerSize();i++){
      ItemStack st=s.getInventory().getItem(i);
      if(st.getItem() instanceof FishItem fi){st.shrink(1);Profile.give(s,CatchRewards.material(fi.fish),1);s.displayClientMessage(Component.literal("Processed "+fi.fish.name()),true);done=true;break;}
     }
     if(!done)s.displayClientMessage(Component.literal("Bring a Fishing Frontier fish to process."),true);
    }
    case "fishermans_workbench","bait_station"->s.openMenu(new SimpleMenuProvider((menu,inv,player)->new CraftingMenu(menu,inv,ContainerLevelAccess.create(w,pos)){
     @Override public boolean stillValid(Player player){return player.level()==w&&w.getBlockState(pos).getBlock()==StationBlock.this&&player.distanceToSqr(pos.getX()+.5,pos.getY()+.5,pos.getZ()+.5)<=64;}
    },Component.literal(Expansion.title(id))));
    case "fish_market","fishing_quest_board","relic_altar","research_table"->StationAccess.station(s,pos,id);
    default->s.displayClientMessage(Component.literal("No available function."),true);
   }
  }
  return InteractionResult.sidedSuccess(w.isClientSide());
 }
}
''',encoding="utf-8")
edit("FrontierNetwork.java",lambda s:rep(rep(s,'Journal.action(p,text.substring(8))','StationAccess.action(p,text.substring(8))'),'send(p,Journal.snapshot(p));','StationAccess.journal(p);'))
edit("Journal.java",lambda s:rep(s,'FrontierNetwork.open(p);','StationAccess.refresh(p);'))
edit("FishingEvents.java",lambda s:rep(s,'Profile.sell(c.getSource().getPlayerOrException());','StationAccess.action(c.getSource().getPlayerOrException(),"sell");'))
def client(s):
    s=rep(s,'a.length==17','a.length==18')
    s=rep(s,'mc.screen instanceof JournalScreen j)j.state=a','mc.screen instanceof JournalScreen j&&j.state[17].equals(a[17]))j.state=a')
    s=rep(s,'JournalScreen(String[] a){super("Fisherman\\\'s Journal");state=a;}', '''JournalScreen(String[] a){super(heading(a[17]));state=a;tab=visible()[0];}
  static String heading(String scope){return scope.equals("journal")?"Fisherman's Journal":Expansion.title(scope);}
  int[] visible(){return switch(state[17]){case "fish_market"->new int[]{2};case "fishing_quest_board"->new int[]{3};case "relic_altar"->new int[]{4};case "research_table"->new int[]{0};default->new int[]{0,1};};}
  @Override public void onClose(){send("journal|close");super.onClose();}'''.replace("\\'","'")) if 'JournalScreen(String[] a){super("Fisherman\\\'s Journal");state=a;}' in s else rep(s,'''JournalScreen(String[] a){super("Fisherman's Journal");state=a;}''','''JournalScreen(String[] a){super(heading(a[17]));state=a;tab=visible()[0];}
  static String heading(String scope){return scope.equals("journal")?"Fisherman's Journal":Expansion.title(scope);}
  int[] visible(){return switch(state[17]){case "fish_market"->new int[]{2};case "fishing_quest_board"->new int[]{3};case "relic_altar"->new int[]{4};case "research_table"->new int[]{0};default->new int[]{0,1};};}
  @Override public void onClose(){send("journal|close");super.onClose();}''')
    s=rep(s,'''center(g,"Fisherman's Journal",x+w/2,y+10,GOLD);''','''center(g,heading(state[17]),x+w/2,y+10,GOLD);''')
    s=rep(s,'int tw=(w-12)/5;for(int i=0;i<5;i++)button(g,tabs[i],x+6+i*tw,y+60,tw-2,18,true,mx,my);g.fill(x+6+tab*tw,y+78,x+6+tab*tw+tw-2,y+80,TEAL);','int[] visible=visible();int tw=(w-12)/visible.length;for(int i=0;i<visible.length;i++){button(g,tabs[visible[i]],x+6+i*tw,y+60,tw-2,18,true,mx,my);if(tab==visible[i])g.fill(x+6+i*tw,y+78,x+6+i*tw+tw-2,y+80,TEAL);}')
    s=rep(s,'int tw=(w-12)/5,top=y+86;for(int i=0;i<5;i++)if(hit(mx,my,x+6+i*tw,y+60,tw-2,18)){tab=i;page=0;return true;}','int[] visible=visible();int tw=(w-12)/visible.length,top=y+86;for(int i=0;i<visible.length;i++)if(hit(mx,my,x+6+i*tw,y+60,tw-2,18)){tab=visible[i];page=0;return true;}')
    return s
edit("FrontierClient.java",client)
edit("FrontierItem.java",lambda s:s.replace("Right-click: collections, skills, quests and market.","Right-click: fish collection and skills. Visit workstations for other functions."))
g=ROOT/"build.gradle";g.write_text(rep(g.read_text(),"version = '0.4.0'","version = '0.4.1'"))
t=ROOT/"src/main/resources/META-INF/neoforge.mods.toml";t.write_text(rep(t.read_text(),'version="0.4.0"','version="0.4.1"'))
print("Station-specific tabs and server-side action restrictions applied.")
