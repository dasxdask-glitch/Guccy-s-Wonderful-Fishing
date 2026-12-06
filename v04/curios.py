from pathlib import Path
import json
root=Path("FishingFrontier-Expanded-source")
res=root/"src/main/resources"
def write(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(v,indent=2))
g=root/"build.gradle"
with g.open("a") as f:
    f.write('\nrepositories { maven { url = "https://maven.theillusivec4.top/"; content { includeGroup("top.theillusivec4.curios") } } }\ndependencies { compileOnly "top.theillusivec4.curios:curios-neoforge:9.5.0+1.21.1:api"; runtimeOnly "top.theillusivec4.curios:curios-neoforge:9.5.0+1.21.1" }\n')
t=res/"META-INF/neoforge.mods.toml"
with t.open("a") as f:
    f.write('\n[[dependencies.fishingfrontier]]\nmodId="curios"\ntype="required"\nversionRange="[9.5.0,10)"\nordering="AFTER"\nside="BOTH"\n')
ids=["tide_charm","frost_charm","abyssal_charm","star_charm","ember_charm"]
write(res/"data/curios/tags/item/charm.json",{"replace":False,"values":["fishingfrontier:"+i for i in ids]})
write(res/"data/fishingfrontier/curios/slots/charm.json",{"size":1})
write(res/"data/fishingfrontier/curios/entities/player.json",{"entities":["minecraft:player"],"slots":["charm"]})
print("Curios dependency and charm slot data added.")
