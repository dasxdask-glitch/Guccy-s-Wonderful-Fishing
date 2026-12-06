"""Apply the visual/combat overhaul on top of the original source archive."""
from pathlib import Path
import shutil,json,re
ROOT=Path("FishingFrontier-Expanded-source")
J=ROOT/"src/main/java/dev/fishingfrontier"
RES=ROOT/"src/main/resources"
def edit(name,fn):
    p=J/name
    p.write_text(fn(p.read_text(encoding="utf-8")),encoding="utf-8")
def rep(text,old,new):
    if old not in text: raise RuntimeError("Patch anchor missing: "+old[:100])
    return text.replace(old,new,1)
for name in ("FrontierBoss.java","Bosses.java","BossRenderer.java"):
    shutil.copyfile(Path("overhaul")/name,J/name)
edit("BossRenderer.java",lambda s:s.replace("(tile%4)*64,(tile/4)*64","(tile%4)*128,(tile/4)*128").replace("LayerDefinition.create(mesh,256,128)","LayerDefinition.create(mesh,512,256)"))
edit("FishingFrontier.java",lambda s:rep(s,"BLOCKS.register(modBus); ITEMS.register(modBus); TABS.register(modBus); DATA.register(modBus);","BLOCKS.register(modBus); ITEMS.register(modBus); TABS.register(modBus); DATA.register(modBus); FrontierBoss.register(modBus);"))
# All Frontier rod catches can trigger reeling, including catches when other fishing mods alter the loot.
# Other mods' loot is preserved as a bonus on successful reels. Vanilla fish are replaced by Frontier fish.
def fishing(s):
    start=s.index("        if(rod!=null &&")
    end=s.index("        int xp=0;",start)
    s=s[:start]+'''        if(rod!=null){
            Catalog.Fish f=choose(w,pos,Profile.level(p),rod.rod.luck()+Profile.attachment(held,"hook",Expansion.HOOKS)*5+Profile.attachment(held,"bobber",Expansion.BOBBERS)*3+(Profile.bait(p).isEmpty()?0:10)+Profile.perk(p,0)*2,p.getRandom(),Profile.get(p,"boss7")>0);
            if(f!=null){
                if(Profile.get(p,"classic")==0){
                    if(!Encounter.isActive(p)){
                        List<ItemStack> bonus=new ArrayList<>();
                        for(ItemStack item:event.getDrops())if(!vanillaFish(item))bonus.add(item.copy());
                        Encounter.begin(p,held,f,pos,bonus);
                    }
                    event.setCanceled(true);
                    return;
                }
                if(event.getDrops().size()==1&&vanillaFish(event.getDrops().get(0))){event.getDrops().set(0,Encounter.rewardFish(p,f,0,held));return;}
            }
        }
'''+s[end:]
    s=rep(s,"        if (eligible.isEmpty()) return null;",'''        if (eligible.isEmpty()&&world.dimension().equals(Level.OVERWORLD)) {
            for(Catalog.Fish f:Catalog.FISH)if(f.tier()==0&&(f.id().equals("perch")||f.id().equals("carp")||f.id().equals("minnow"))){eligible.add(f);counts[0]++;}
        }
        if (eligible.isEmpty()) return null;''')
    return rep(s,'            .then(Commands.literal("classic")','''            .then(Commands.literal("practice").executes(c->{ServerPlayer p=c.getSource().getPlayerOrException();Encounter.practice(p);return 1;}))
            .then(Commands.literal("classic")''')
edit("FishingEvents.java",fishing)
def encounter(s):
    s=rep(s,"int usedCount=0;","int usedCount=0;boolean practice=false;List<ItemStack> bonus=List.of();")
    anchor=' void sync(ServerPlayer p,String type)'
    s=rep(s,anchor,''' static void begin(ServerPlayer p,ItemStack rod,Catalog.Fish f,BlockPos pos,List<ItemStack> bonus){
  if(isActive(p))return;Encounter e=new Encounter(p,rod,f,pos);e.bonus=List.copyOf(bonus);ACTIVE.put(p.getUUID(),e);e.sync(p,"start");
 }
 static void practice(ServerPlayer p){
  if(isActive(p)){p.sendSystemMessage(Component.literal("Finish your current catch first."));return;}
  ItemStack rod=p.getMainHandItem();if(!(rod.getItem() instanceof FrontierRod))rod=p.getOffhandItem();
  if(!(rod.getItem() instanceof FrontierRod)){p.sendSystemMessage(Component.literal("Hold a Fishing Frontier rod to practice."));return;}
  Encounter e=new Encounter(p,rod,Catalog.FISH.get(0),p.blockPosition());e.practice=true;ACTIVE.put(p.getUUID(),e);e.sync(p,"start");
  p.sendSystemMessage(Component.literal("Practice reel: no items, coins or XP awarded."));
 }
'''+anchor)
    s=rep(s,"p.getMainHandItem()!=e.rod&&p.getOffhandItem()!=e.rod","p.getMainHandItem().getItem()!=e.rod.getItem()&&p.getOffhandItem().getItem()!=e.rod.getItem()")
    s=rep(s,"ACTIVE.remove(p.getUUID());if(e.game.won){Profile.give(p,rewardFish(p,e.fish,e.game.best,e.rod));","ACTIVE.remove(p.getUUID());if(e.practice){FrontierNetwork.send(p,e.game.won?\"end|Practice complete!\":\"end|Practice ended. Try again!\");return;}if(e.game.won){Profile.give(p,rewardFish(p,e.fish,e.game.best,e.rod));for(ItemStack extra:e.bonus)Profile.give(p,extra);")
    return s
edit("Encounter.java",encounter)
# Vanilla-styled scalable GUI. One coordinate system for rendering and hit tests, even at large GUI scales.
def gui(s):
    s=rep(s,"static final int GOLD=0xffefcf85,WHITE=0xffe6f4f4,MUTED=0xff9ab9c5,TEAL=0xff77e1b5;","static final int GOLD=0xff6d481e,WHITE=0xff383838,MUTED=0xff656565,TEAL=0xff277d56;")
    s=rep(s,"static final int[] RARITY={0xffcccccc,0xff75dc8f,0xff76c4ff,0xffc595ff,0xffffcc65,0xffff808e,0xff90f8f6};","static final int[] RARITY={0xff505050,0xff287f3c,0xff2866a1,0xff8039a8,0xffa66a14,0xffb33e50,0xff216f78};")
    s=rep(s,'  Panel(String title){super(Component.literal(title));} public boolean isPauseScreen(){return false;}','''  float scale=1;int ox=0,oy=0;
  Panel(String title){super(Component.literal(title));} public boolean isPauseScreen(){return false;}
  void layout(int w,int h){scale=Math.max(.1f,Math.min(1f,Math.min((width-8f)/w,(height-8f)/h)));ox=Math.round((width-w*scale)/2);oy=Math.round((height-h*scale)/2);}
  void begin(GuiGraphics g){g.fill(0,0,width,height,0x99000000);g.pose().pushPose();g.pose().translate(ox,oy,0);g.pose().scale(scale,scale,1);}
  void end(GuiGraphics g){g.pose().popPose();}
  int lx(double v){return (int)Math.floor((v-ox)/scale);}
  int ly(double v){return (int)Math.floor((v-oy)/scale);}
  void slot(GuiGraphics g,int x,int y,int w,int h){g.fill(x,y,x+w,y+h,0xff8b8b8b);g.fill(x,y,x+w,y+1,0xff555555);g.fill(x,y,x+1,y+h,0xff555555);g.fill(x,y+h-1,x+w,y+h,0xffffffff);g.fill(x+w-1,y,x+w,y+h,0xffffffff);}
''')
    s=rep(s,"g.drawCenteredString(font,t,x,y,c);","g.drawString(font,t,x-font.width(t)/2,y,c,false);")
    i=s.index("  void frame(");j=s.index("  boolean hit(",i)
    s=s[:i]+'''  void frame(GuiGraphics g,int x,int y,int w,int h){
   g.fill(x,y,x+w,y+h,0xff202020);g.fill(x+1,y+1,x+w-1,y+h-1,0xff555555);g.fill(x+2,y+2,x+w-3,y+h-3,0xffc6c6c6);
   g.fill(x+2,y+2,x+w-3,y+4,0xffffffff);g.fill(x+2,y+2,x+4,y+h-3,0xffffffff);
   g.fill(x+4,y+h-5,x+w-3,y+h-3,0xff858585);g.fill(x+w-5,y+4,x+w-3,y+h-3,0xff858585);
   g.fill(x+7,y+28,x+w-7,y+29,0xff929292);g.fill(x+7,y+29,x+w-7,y+30,0xffeeeeee);
  }
  void button(GuiGraphics g,String name,int x,int y,int w,int h,boolean enabled,int mx,int my){
   boolean hover=enabled&&hit(mx,my,x,y,w,h);int color=!enabled?0xffa3a3a3:hover?0xffa3a7b5:0xff8b8b8b;
   g.fill(x,y,x+w,y+h,0xff3c3c3c);g.fill(x+1,y+1,x+w-1,y+h-1,color);
   g.fill(x+1,y+1,x+w-1,y+2,hover?0xffffffff:0xffd0d0d0);g.fill(x+1,y+1,x+2,y+h-2,0xffd0d0d0);
   g.fill(x+1,y+h-2,x+w-1,y+h-1,0xff575757);
   center(g,font.plainSubstrByWidth(name,w-4),x+w/2,y+(h-8)/2,enabled?0xffffffff:0xff666666);
  }
'''+s[j:]
    s=rep(s,"g.fill(x,y+12,x+w,y+23,0xff0a1620);","slot(g,x,y+12,w,11);")
    s=rep(s,"w=Math.min(348,width-12);h=Math.min(248,height-12);x=(width-w)/2;y=(height-h)/2;","w=326;h=248;x=0;y=0;layout(w,h);")
    s=rep(s,"w=Math.min(380,width-12);h=Math.min(254,height-12);x=(width-w)/2;y=(height-h)/2;","w=356;h=254;x=0;y=0;layout(w,h);")
    s=s.replace("{frame(g,x,y,w,h);","{begin(g);mx=lx(mx);my=ly(my);frame(g,x,y,w,h);")
    s=rep(s,'"F I S H I N G   F R O N T I E R"','"Reel in your catch"')
    s=rep(s,'"FISHERMAN\'S JOURNAL"','"Fisherman\'s Journal"')
    s=rep(s,"g.fill(wx-2,wy-2,wx+ww+2,wy+wh+2,0xff527b91);","slot(g,wx-2,wy-2,ww+4,wh+4);")
    s=rep(s,"g.fill(wx+2,zoneY,wx+ww-2,zoneY+2,TEAL);","g.fill(wx+2,zoneY,wx+ww-2,zoneY+2,0xffadf1b1);")
    s=rep(s,"g.fill(wx+2,zoneY+zoneH-2,wx+ww-2,zoneY+zoneH,TEAL);","g.fill(wx+2,zoneY+zoneH-2,wx+ww-2,zoneY+zoneH,0xff4a9959);")
    s=rep(s,"0xffff866d:GOLD","0xffa8392b:GOLD")
    s=rep(s,'w-24,18,true,mx,my);\n  }','w-24,18,true,mx,my);end(g);\n  }')
    s=rep(s,'56,18,true,mx,my);\n  }','56,18,true,mx,my);end(g);\n  }')
    s=rep(s,"mouseClicked(double mx,double my,int button){if(button==0)","mouseClicked(double mx,double my,int button){mx=lx(mx);my=ly(my);if(button==0)")
    s=rep(s,"mouseClicked(double mx,double my,int b){if(b!=0)","mouseClicked(double mx,double my,int b){mx=lx(mx);my=ly(my);if(b!=0)")
    s=rep(s,'g.renderItem(new ItemStack(FishingFrontier.item(found?f.id():"fishermans_journal")),x+10,yy);','slot(g,x+8,yy-1,18,18);if(found)g.renderItem(new ItemStack(FishingFrontier.item(f.id())),x+9,yy);else center(g,"?",x+17,yy+4,0xffdddddd);')
    s=rep(s,'g.renderItem(new ItemStack(FishingFrontier.item(Journal.SHOP[i])),x+10,yy);','slot(g,x+8,yy-1,18,18);g.renderItem(new ItemStack(FishingFrontier.item(Journal.SHOP[i])),x+9,yy);')
    s=s.replace("0xff405766","0xff8b8b8b")
    s=rep(s,'button(g,"<",x+10,y+h-24,30,18,page>0,mx,my);button(g,">",x+44,y+h-24,30,18,tab==0||tab==2,mx,my);txt(g,"Page "+(page+1),x+84,y+h-19,MUTED);','if(tab==0||tab==2){button(g,"<",x+10,y+h-24,30,18,page>0,mx,my);button(g,">",x+44,y+h-24,30,18,true,mx,my);txt(g,"Page "+(page+1),x+84,y+h-19,MUTED);}')
    # Vanilla journal has six information rows at full scale, no text overlap.
    return s
edit("FrontierClient.java",gui)
lang=RES/"assets/fishingfrontier/lang/en_us.json"
data=json.loads(lang.read_text())
for id,name in zip(("river_guardian","sunken_captain","frostjaw","drowned_king","magma_colossus","void_angler","timekeeper","primordial_leviathan"),("River Guardian","The Sunken Captain","Frostjaw","The Drowned King","Magma Colossus","The Void Angler","Timekeeper","Primordial Leviathan")):
    data["entity.fishingfrontier."+id]=name
lang.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
# Distinguish the new build from the previous artifact in the mods list.
gradle=ROOT/"build.gradle"
gradle.write_text(rep(gradle.read_text(),"version = '0.2.0'","version = '0.3.0'"))
toml=RES/"META-INF/neoforge.mods.toml"
toml.write_text(rep(toml.read_text(),'version="0.2.0"','version="0.3.0"'))
print("Applied boss, fishing trigger, GUI, and version changes.")
