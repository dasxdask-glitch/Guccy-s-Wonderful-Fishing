from pathlib import Path
import json,re,shutil
F=Path("FishingFrontier-Expanded-source");B=Path("FrontierBosses-source")
J=F/"src/main/java/dev/fishingfrontier";BJ=B/"src/main/java/dev/frontierbosses"
R=F/"src/main/resources";D=R/"data/fishingfrontier";A=R/"assets/fishingfrontier"
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2))
def edit(p,fn):p.write_text(fn(p.read_text()),encoding="utf-8")
def rep(s,a,b):
 if a not in s:raise RuntimeError("Missing QoL anchor: "+a[:120])
 return s.replace(a,b,1)
stations={
"fishermans_workbench":(["SIS","PCP","PPP"],{"S":"minecraft:string","I":"minecraft:iron_ingot","P":"minecraft:oak_planks","C":"minecraft:crafting_table"}),
"fish_market":(["EPE","PCP","PPP"],{"E":"minecraft:emerald","P":"minecraft:oak_planks","C":"minecraft:barrel"}),
"fishing_quest_board":(["PPP","SIS","PPP"],{"P":"minecraft:oak_planks","S":"minecraft:paper","I":"minecraft:ink_sac"}),
"fish_processor":(["III","PCP","PPP"],{"I":"minecraft:iron_ingot","P":"minecraft:oak_planks","C":"minecraft:stonecutter"})}
for id,(pattern,keys) in stations.items():
 write(D/"recipe"/(id+".json"),{"type":"minecraft:crafting_shaped","category":"misc","pattern":pattern,"key":{k:{"item":v} for k,v in keys.items()},"result":{"id":"fishingfrontier:"+id,"count":1}})
charms="tide_charm frost_charm abyssal_charm star_charm ember_charm".split()
edit(J/"FishingFrontier.java",lambda s:rep(s,'for (String id : SeaCharm.IDS) CONTENT.put(id,ITEMS.register(id,()->new SeaCharm(id)));','for (String id : new String[]{'+','.join(json.dumps(x) for x in charms)+'}) CONTENT.put(id,ITEMS.register(id,()->new FrontierItem(id)));'))
edit(J/"Expansion.java",lambda s:rep(s,"LEGACY=Set.of(","LEGACY=Set.of("+','.join(json.dumps(x) for x in charms)+","))
(J/"SeaCharm.java").unlink()
for id in charms:(D/"recipe"/(id+".json")).unlink(missing_ok=True)
for path in [R/"data/curios",D/"curios"]:
 if path.exists():shutil.rmtree(path)
p=F/"build.gradle";s=p.read_text();s=re.sub(r'^repositories \{ maven \{ url = "https://maven.theillusivec4.top/"[^\n]*\n','',s,flags=re.M);s=re.sub(r'^dependencies \{ compileOnly "top.theillusivec4.curios:[^\n]*\n','',s,flags=re.M);assert 'top.theillusivec4' not in s;p.write_text(s)
p=R/"META-INF/neoforge.mods.toml";s=p.read_text();s=re.sub(r'\[\[dependencies\.fishingfrontier\]\]\s*\nmodId="curios"[\s\S]*?(?=\[\[|\Z)','',s);assert 'modId="curios"' not in s;p.write_text(s)
# Preserve inert legacy item IDs, but no creative availability or recipes.
# Introduce two consumable armor upgrade templates.
templates=["tideforged_upgrade_template","astral_upgrade_template"]
edit(J/"ForgedGear.java",lambda s:rep(rep(s,'new String[]{"tideforged_ingot","astral_alloy"}','new String[]{"tideforged_ingot","astral_alloy","tideforged_upgrade_template","astral_upgrade_template"}'),'new String[]{material},i<5?new int[]{count,i==0?1:2}:new int[]{count}','new String[]{material,prefix+"_upgrade_template"},i<5?new int[]{count,i==0?1:2}:new int[]{count,1}'))
# Add more workbench recipes. Namespaced vanilla outputs are supported.
extra=[
("minecraft:lead",["minecraft:string","minecraft:slime_ball"],[4,1]),
("minecraft:name_tag",["minecraft:paper","minecraft:iron_nugget"],[2,1]),
("minecraft:compass",["minecraft:iron_ingot","minecraft:redstone"],[4,1]),
("minecraft:clock",["minecraft:gold_ingot","minecraft:redstone"],[4,1]),
("minecraft:spyglass",["minecraft:copper_ingot","minecraft:amethyst_shard"],[2,1]),
("minecraft:bundle",["minecraft:leather","minecraft:string"],[1,1]),
("minecraft:fishing_rod",["minecraft:stick","minecraft:string"],[3,2]),
("minecraft:crossbow",["minecraft:stick","minecraft:iron_ingot","minecraft:string","minecraft:tripwire_hook"],[3,1,2,1]),
("minecraft:bow",["minecraft:stick","minecraft:string"],[3,3]),
("minecraft:shield",["minecraft:oak_planks","minecraft:iron_ingot"],[6,1]),
("minecraft:barrel",["minecraft:oak_planks","minecraft:oak_slab"],[6,2]),
("minecraft:bucket",["minecraft:iron_ingot"],[3]),
("minecraft:saddle",["minecraft:leather","minecraft:iron_ingot","minecraft:string"],[3,1,2]),
("minecraft:trident",["minecraft:prismarine_shard","minecraft:prismarine_crystals","leviathan_scale","minecraft:diamond"],[6,4,2,2]),
("minecraft:heart_of_the_sea",["abyssal_pearl","celestial_fragment","minecraft:nautilus_shell"],[4,3,2]),
("minecraft:experience_bottle",["minecraft:glass_bottle","golden_scale","minecraft:lapis_lazuli"],[1,1,2]),
("earthworm",["minecraft:dirt","minecraft:wheat_seeds"],[1,2]),
("minnow_bait",["minecraft:cod"],[1]),
("glow_worm",["earthworm","minecraft:glowstone_dust"],[1,1]),
("molten_bait",["earthworm","minecraft:blaze_powder"],[1,1]),
("void_bait",["minnow_bait","minecraft:ender_pearl"],[1,1]),
("iron_hook",["minecraft:iron_ingot","minecraft:string"],[1,1]),
("reinforced_line",["minecraft:string","minecraft:iron_nugget"],[3,2]),
("crystal_bobber",["frozen_crystal","minecraft:cork" if False else "minecraft:oak_planks"],[1,1]),
("captains_hook",["minecraft:iron_ingot","golden_scale","abyssal_pearl"],[1,1,1]),
("leviathan_scale",["abyssal_pearl","celestial_fragment","golden_scale"],[1,1,1])]
rows=[]
for id,ins,counts in extra:rows.append('  r.add(new Recipe('+json.dumps(id)+',new String[]{'+','.join(json.dumps(x) for x in ins)+'},new int[]{'+','.join(map(str,counts))+'}));')
edit(J/"ForgedGear.java",lambda s:rep(rep(s,"  return List.copyOf(r);","\n".join(rows)+"\n  return List.copyOf(r);"),"Profile.give(p,r.id,1);","Profile.give(p,new ItemStack(ingredient(r.id),1));"))
edit(J/"FrontierClient.java",lambda s:s.replace("new ItemStack(FishingFrontier.item(r.id()))","new ItemStack(ForgedGear.ingredient(r.id()))").replace('txt(g,Expansion.title(r.id()),31,y+1,WHITE);','txt(g,ForgedGear.ingredient(r.id()).getDescription().getString(),31,y+1,WHITE);'))
# 1.21.1 has no obtainable bundle in ordinary survival; omit the experimental recipe.
edit(J/"ForgedGear.java",lambda s:re.sub(r'^.*r.add\(new Recipe\("minecraft:bundle".*\n','',s,flags=re.M))
# Template duplication uses vanilla crafting, consuming diamonds and a base material.
for id,base in zip(templates,["minecraft:prismarine","minecraft:end_stone"]):
 write(D/"recipe"/(id+"_duplicate.json"),{"type":"minecraft:crafting_shaped","category":"misc","pattern":["DTD","DBD","DDD"],"key":{"D":{"item":"minecraft:diamond"},"T":{"item":"fishingfrontier:"+id},"B":{"item":base}},"result":{"id":"fishingfrontier:"+id,"count":2}})
 write(A/"models/item"/(id+".json"),{"parent":"minecraft:item/generated","textures":{"layer0":"fishingfrontier:item/"+id}})
p=A/"lang/en_us.json";lang=json.loads(p.read_text())
for id in templates:lang["item.fishingfrontier."+id]=id.replace("_"," ").title()
write(p,lang)
# Greatly reduce loot and add template chances per chest.
def entry(id,weight):return {"type":"minecraft:item","name":id,"weight":weight}
def lootpool(items,rolls=2):return {"rolls":rolls,"entries":[entry(k,v) for k,v in items]}
def template(id,chance):return {"rolls":1,"conditions":[{"condition":"minecraft:random_chance","chance":chance}],"entries":[entry("fishingfrontier:"+id,1)]}
rates={"fishing_outpost":(.08,.0),"abandoned_cabin":(.10,.0),"sunken_sanctuary":(.22,.015),"frozen_shrine":(.16,.01),"astral_observatory":(.18,.07),"temple_of_the_seven_seas":(.30,.04)}
for p in (D/"loot_table/chests").glob("*.json"):
 t,a=rates.get(p.stem,(0,0))
 items=[("minecraft:string",7),("minecraft:bone",6),("minecraft:iron_nugget",5),("minecraft:kelp",7),("fishingfrontier:fish_scales",6),("fishingfrontier:earthworm",5),("minecraft:iron_ingot",2),("fishingfrontier:golden_scale",1)]
 if p.stem in ("sunken_sanctuary","temple_of_the_seven_seas"):items.append(("fishingfrontier:abyssal_pearl",1))
 if p.stem=="astral_observatory":items.append(("fishingfrontier:celestial_fragment",1))
 if p.stem=="frozen_shrine":items.append(("fishingfrontier:frozen_crystal",1))
 pools=[lootpool(items)]
 if t:pools.append(template(templates[0],t))
 if a:pools.append(template(templates[1],a))
 write(p,{"type":"minecraft:chest","pools":pools})
# Each candidate region is roughly four times larger in area.
for root,ns in [(F,"fishingfrontier"),(B,"frontierbosses")]:
 for p in (root/"src/main/resources/data"/ns/"worldgen/structure_set").glob("*.json"):
  d=json.loads(p.read_text());d["placement"]["spacing"]*=2;d["placement"]["separation"]*=2;write(p,d)
# Reduce fishing crate frequency, opening payouts, and vanilla loot amounts.
edit(J/"CatchRewards.java",lambda s:s.replace(".075f+Profile.perk(p,1)*.008f",".025f+Profile.perk(p,1)*.003f").replace(".48f+f.tier()*.06f",".32f+f.tier()*.04f"))
edit(J/"FrontierItem.java",lambda s:s.replace("50*(crate+1)*(crate+1)","8*(crate+1)*(crate+1)"))
p=J/"VanillaRewards.java";s=p.read_text();i=s.index("  switch(tier){");s=s[:i]+'''  switch(tier){
   case 0->give(p,Items.IRON_NUGGET,1+rng.nextInt(3));
   case 1->give(p,Items.IRON_INGOT,1);
   case 2->{give(p,Items.GOLD_INGOT,1);if(rng.nextFloat()<.15f)give(p,Items.EMERALD,1);}
   case 3->{give(p,Items.IRON_INGOT,2);if(rng.nextFloat()<.20f)give(p,Items.DIAMOND,1);}
   case 4->{give(p,Items.PRISMARINE_CRYSTALS,2);if(rng.nextFloat()<.25f)give(p,Items.DIAMOND,1);}
   default->{give(p,Items.ENDER_PEARL,2);if(rng.nextFloat()<.35f)give(p,Items.DIAMOND,1);if(rng.nextFloat()<.025f)give(p,Items.NETHERITE_SCRAP,1);}
  }
 }
}
''';p.write_text(s)
p=BJ/"VanillaRewards.java";s=p.read_text();i=s.index("  switch(id){");s=s[:i]+'''  switch(id){
   case 0->drop(w,m,Items.IRON_INGOT,2);
   case 1->drop(w,m,Items.GOLD_INGOT,2);
   case 2->drop(w,m,Items.PACKED_ICE,4);
   case 3->{drop(w,m,Items.PRISMARINE_CRYSTALS,3);if(rng.nextFloat()<.15f)drop(w,m,Items.TRIDENT,1);}
   case 4->{drop(w,m,Items.BLAZE_ROD,2);if(rng.nextFloat()<.20f)drop(w,m,Items.NETHERITE_SCRAP,1);}
   case 5->drop(w,m,Items.ENDER_PEARL,3);
   case 6->drop(w,m,Items.EXPERIENCE_BOTTLE,3);
   case 7->{drop(w,m,Items.DIAMOND,2);if(rng.nextFloat()<.15f)drop(w,m,Items.NETHERITE_SCRAP,1);}
  }
 }
}
''';p.write_text(s)
print("Added station recipes, expanded forge, rare upgrade templates; retired charms and Curios; reduced structure density and loot.")
