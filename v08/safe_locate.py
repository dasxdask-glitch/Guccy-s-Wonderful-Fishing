from pathlib import Path
ROOT=Path("FishingFrontier-Expanded-source")
J=ROOT/"src/main/java/dev/fishingfrontier"
(J/"SafeLocate.java").write_text('''package dev.fishingfrontier;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.CommandEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import java.util.regex.Pattern;

// Intercept the vanilla command before the potentially blocking worldgen search.
@EventBusSubscriber(modid=FishingFrontier.ID)
public final class SafeLocate {
 private static final Pattern LOCATE=Pattern.compile("^/?(?:minecraft:)?locate\\\\s+structure\\\\s+([^\\\\s]+)\\\\s*$");
 @SubscribeEvent public static void onCommand(CommandEvent event){
  var parsed=event.getParseResults();
  var match=LOCATE.matcher(parsed.getReader().getString().trim());
  if(!match.matches())return;
  String key=match.group(1);
  if(!key.startsWith("fishingfrontier:")&&!key.startsWith("#fishingfrontier:"))return;
  event.setCanceled(true);
  var source=parsed.getContext().getSource();
  if(!(source.getEntity() instanceof ServerPlayer player)){
   source.sendFailure(Component.literal("Use /frontier locate from an in-world player."));return;
  }
  if(key.startsWith("#")){source.sendFailure(Component.literal("Use an individual Fishing Frontier structure ID, not a tag."));return;}
  StructureSearch.locate(player,key.substring("fishingfrontier:".length()));
 }
}
''',encoding="utf-8")
# Limit even the non-generating relic predictions to a short main-thread budget.
p=J/"ArenaLocator.java";s=p.read_text()
a="  for(int dz=-4;dz<=4;dz++)for(int dx=-4;dx<=4;dx++){"
b="""  long deadline=System.nanoTime()+12_000_000L;
  // Search nearest regions first. Stop between candidates if the tick budget is spent.
  for(int ring=0;ring<=4;ring++)for(int dz=-ring;dz<=ring;dz++)for(int dx=-ring;dx<=ring;dx++){
   if(Math.max(Math.abs(dx),Math.abs(dz))!=ring)continue;
   if(System.nanoTime()>deadline)return best;"""
assert a in s;s=s.replace(a,b,1);p.write_text(s)
# Tell the player why a limited search can return nothing.
p=J/"StructureSearch.java";s=p.read_text().replace("This search does not generate chunks.","This safe search only checks loaded chunks; use the relevant relic for approximate arena directions.")
p.write_text(s)
print("Redirected mod-specific vanilla locate commands before the vanilla search; bounded relic candidate sampling.")
