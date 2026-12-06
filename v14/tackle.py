from pathlib import Path
import json,re
F=Path("FishingFrontier-Expanded-source");J=F/"src/main/java/dev/fishingfrontier";R=F/"src/main/resources";D=R/"data/fishingfrontier";A=R/"assets/fishingfrontier"
def edit(n,fn):
 p=J/(n+".java");p.write_text(fn(p.read_text()))
def rep(s,a,b):
 assert a in s,a
 return s.replace(a,b,1)
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2))
lures=["spinner_lure","spoon_lure","crystal_jig"]
edit("Expansion",lambda s:rep(rep(s,'"tackle_box",',''),'public static final List<String> ITEMS;','public static final String[] LURES={"spinner_lure","spoon_lure","crystal_jig"};\n    public static final List<String> ITEMS;').replace('{BAITS,HOOKS,LINES,BOBBERS,RELICS,DROPS,CRATES}','{BAITS,HOOKS,LINES,BOBBERS,RELICS,DROPS,CRATES,LURES}'))
# Restoring the existing tackle box ID: remove it only from LEGACY.
p=J/"Expansion.java";s=p.read_text()
if '"tackle_box"' not in s:s=s.replace('"fishermans_journal",','"fishermans_journal","tackle_box",',1)
p.write_text(s)
for id,ingredients in [("tackle_box",["minecraft:chest","minecraft:iron_ingot","minecraft:string"]),("spinner_lure",["minecraft:iron_nugget","minecraft:string","minecraft:feather"]),("spoon_lure",["minecraft:gold_ingot","minecraft:iron_nugget"]),("crystal_jig",["frozen_crystal","minecraft:iron_nugget","minecraft:string"])]:
 write(D/"recipe"/(id+".json"),{"type":"minecraft:crafting_shapeless","category":"misc","ingredients":[{"item":x if ":" in x else "fishingfrontier:"+x} for x in ingredients],"result":{"id":"fishingfrontier:"+id,"count":1}})
 write(A/"models/item"/(id+".json"),{"parent":"minecraft:item/generated","textures":{"layer0":"fishingfrontier:item/"+id}})
p=A/"lang/en_us.json";lang=json.loads(p.read_text())
for id in lures:lang["item.fishingfrontier."+id]=id.replace("_"," ").title()
write(p,lang)
(J/"TackleBox.java").write_text('''package dev.fishingfrontier;
import java.util.*;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
final class TackleBox {
 record Part(String id,String slot){}
 static final List<Part> PARTS=parts();
 static List<Part> parts(){
  List<Part> a=new ArrayList<>();
  for(String id:Expansion.HOOKS)if(!Expansion.LEGACY.contains(id))a.add(new Part(id,"hook"));
  for(String id:Expansion.LINES)if(!Expansion.LEGACY.contains(id))a.add(new Part(id,"line"));
  for(String id:Expansion.BOBBERS)if(!Expansion.LEGACY.contains(id))a.add(new Part(id,"bobber"));
  for(String id:Expansion.LURES)a.add(new Part(id,"lure"));
  return List.copyOf(a);
 }
 static ItemStack rod(ServerPlayer p){
  if(p.getMainHandItem().is(FishingFrontier.item("tackle_box"))&&p.getOffhandItem().getItem() instanceof FrontierRod)return p.getOffhandItem();
  if(p.getOffhandItem().is(FishingFrontier.item("tackle_box"))&&p.getMainHandItem().getItem() instanceof FrontierRod)return p.getMainHandItem();
  return ItemStack.EMPTY;
 }
 static void open(ServerPlayer p){
  ItemStack rod=rod(p);if(rod.isEmpty()){p.sendSystemMessage(Component.literal("Hold the tackle box and a Frontier rod in opposite hands."));return;}
  StringBuilder b=new StringBuilder("tackle");
  for(Part part:PARTS){b.append("|").append(Profile.attached(rod,part.slot()).equals(part.id())?"2":p.isCreative()||ForgedGear.count(p,FishingFrontier.item(part.id()))>0?"1":"0");}
  FrontierNetwork.send(p,b.toString());
 }
 static void apply(ServerPlayer p,int index){
  ItemStack rod=rod(p);if(rod.isEmpty()||index<0||index>=PARTS.size())return;
  Part part=PARTS.get(index);String old=Profile.attached(rod,part.slot());
  if(old.equals(part.id())){Profile.attach(rod,part.slot(),"");if(!p.isCreative())Profile.give(p,part.id(),1);open(p);return;}
  if(!p.isCreative()){
   boolean found=false;
   for(int i=0;i<36;i++){ItemStack st=p.getInventory().getItem(i);if(st.is(FishingFrontier.item(part.id()))){st.shrink(1);found=true;break;}}
   if(!found)return;
   if(!old.isEmpty()&&FishingFrontier.CONTENT.containsKey(old))Profile.give(p,old,1);
  }
  Profile.attach(rod,part.slot(),part.id());p.getInventory().setChanged();open(p);
 }
}
''')
edit("FrontierItem",lambda s:rep(s,'if(id.equals("fishermans_journal")','if(id.equals("tackle_box")){TackleBox.open(s);return InteractionResultHolder.success(st);}\n if(id.equals("fishermans_journal")'))
edit("FrontierNetwork",lambda s:rep(s,'static void input(ServerPlayer p,String text){','static void input(ServerPlayer p,String text){if(text.matches("tackle[0-9]{1,2}")){TackleBox.apply(p,Integer.parseInt(text.substring(6)));return;}'))
edit("FishingEvents",lambda s:rep(s,'rod.rod.luck()+Profile.attachment','rod.rod.luck()+Profile.attachment(held,"lure",Expansion.LURES)*6+Profile.attachment(held,"line",Expansion.LINES)*2+Profile.attachment'))
edit("SpecialFishing",lambda s:rep(s,'r.rod.luck(),p.getRandom()','r.rod.luck()+Profile.attachment(q.stack,"lure",Expansion.LURES)*6+Profile.attachment(q.stack,"line",Expansion.LINES)*2,p.getRandom()'))
edit("FrontierRod",lambda s:rep(s,'new String[]{"hook","line","bobber"}','new String[]{"hook","line","bobber","lure"}'))
def client(s):
 s=rep(s,'if(a.length==ForgedGear.RECIPES.size()+1','if(a.length==TackleBox.PARTS.size()+1&&a[0].equals("tackle")){if(mc.screen instanceof TackleScreen t)t.state=a;else mc.setScreen(new TackleScreen(a));return;}if(a.length==ForgedGear.RECIPES.size()+1')
 return s[:s.rfind("}")]+''' static final class TackleScreen extends Panel {
  String[] state;int page=0;final int w=350,h=220;
  TackleScreen(String[] a){super("Tackle Box");state=a;}
  @Override protected void init(){layout(w,h);}
  @Override public void render(GuiGraphics g,int mx,int my,float delta){
   begin(g);mx=lx(mx);my=ly(my);frame(g,0,0,w,h);center(g,"Tackle Box",w/2,10,GOLD);
   txt(g,"Install or remove rod attachments from inventory",10,34,MUTED);
   for(int i=page*6;i<Math.min(TackleBox.PARTS.size(),page*6+6);i++){
    var r=TackleBox.PARTS.get(i);int y=50+(i-page*6)*22;
    slot(g,9,y,18,18);g.renderItem(new ItemStack(FishingFrontier.item(r.id())),10,y+1);
    txt(g,Expansion.title(r.id())+" ("+r.slot()+")",31,y+5,WHITE);
    button(g,state[i+1].equals("2")?"Remove":"Install",w-70,y,60,19,!state[i+1].equals("0"),mx,my);
   }
   button(g,"<",10,h-25,30,18,page>0,mx,my);button(g,">",45,h-25,30,18,(page+1)*6<TackleBox.PARTS.size(),mx,my);
   button(g,"Close",w-66,h-25,56,18,true,mx,my);end(g);
  }
  @Override public boolean mouseClicked(double mx,double my,int b){if(b!=0)return false;mx=lx(mx);my=ly(my);
   if(hit(mx,my,10,h-25,30,18)){page=Math.max(0,page-1);return true;}
   if(hit(mx,my,45,h-25,30,18)){if((page+1)*6<TackleBox.PARTS.size())page++;return true;}
   if(hit(mx,my,w-66,h-25,56,18)){onClose();return true;}
   for(int i=page*6;i<Math.min(TackleBox.PARTS.size(),page*6+6);i++)if(hit(mx,my,w-70,50+(i-page*6)*22,60,19)&&!state[i+1].equals("0")){send("tackle"+i);return true;}
   return false;
  }
 }
}
'''
edit("FrontierClient",client)
print("Added functional portable tackle box and three lures, with persistent rod attachments.")
