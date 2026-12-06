package dev.fishingfrontier;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.*;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import java.util.*;

@EventBusSubscriber(modid=FishingFrontier.ID,bus=EventBusSubscriber.Bus.MOD,value=Dist.CLIENT)
public final class BossRenderer extends EntityRenderer<FrontierBoss> {
 final int id; final ModelPart model;
 final List<String> fins=new ArrayList<>(),tails=new ArrayList<>(),arms=new ArrayList<>();
 @SubscribeEvent public static void register(EntityRenderersEvent.RegisterRenderers e){
  for(int i=0;i<FrontierBoss.IDS.length;i++){int index=i;e.registerEntityRenderer(FrontierBoss.BOSSES.get(i).get(),ctx->new BossRenderer(ctx,index));}
 }
 BossRenderer(EntityRendererProvider.Context ctx,int id){super(ctx);this.id=id;this.shadowRadius=id==7?1.1f:.6f;model=create(id);}
 // Six atlas tiles: skin, armor, fin, eyes, dark, accent. Each cube maps into a shaded pixel tile.
 void cube(PartDefinition root,String name,int tile,float px,float py,float pz,float x,float y,float z,float w,float h,float d){
  root.addOrReplaceChild(name,CubeListBuilder.create().texOffs((tile%4)*64,(tile/4)*64).addBox(x,y,z,w,h,d),PartPose.offset(px,py,pz));
  if(name.startsWith("fin"))fins.add(name);if(name.startsWith("tail"))tails.add(name);if(name.startsWith("arm"))arms.add(name);
 }
 void box(PartDefinition r,String n,int tile,float x,float y,float z,float w,float h,float d){cube(r,n,tile,0,0,0,x,y,z,w,h,d);}
 ModelPart create(int n){
  MeshDefinition mesh=new MeshDefinition();PartDefinition r=mesh.getRoot();
  switch(n){
   case 0 -> { // Mossy turtle guardian, carved stone armor and flippers.
    box(r,"body",0,-11,-7,-13,22,12,25);box(r,"shell",1,-12,-12,-10,24,7,20);box(r,"ridge",5,-7,-15,-6,14,4,12);
    box(r,"head",0,-6,-6,-21,12,10,9);box(r,"beak",4,-4,0,-24,8,4,4);
    box(r,"eyeL",3,-7,-4,-20,2,3,3);box(r,"eyeR",3,5,-4,-20,2,3,3);
    for(int s:new int[]{-1,1}){cube(r,"finFront"+s,2,s*10,1,-7,s<0?-11:0,-2,-4,11,4,9);cube(r,"finBack"+s,2,s*10,1,7,s<0?-9:0,-2,-3,9,4,7);}
    cube(r,"tail",0,0,0,11,-3,-2,0,6,5,8);for(int k=0;k<4;k++)box(r,"moss"+k,5,-9+k*5,-14,-8+(k%2)*9,4,3,5);
   }
   case 1 -> { // Spectral captain: coat, hat, broad shoulders, spectral anchor arm.
    box(r,"coat",0,-7,-27,-4,14,20,9);box(r,"waist",5,-7,-12,-5,14,3,11);box(r,"head",1,-5,-38,-5,10,10,10);
    box(r,"hatBrim",4,-10,-40,-7,20,3,14);box(r,"hat",0,-7,-47,-5,14,8,10);box(r,"hatBadge",5,-2,-45,-6,4,4,2);
    box(r,"eyeL",3,-4,-35,-6,3,2,1);box(r,"eyeR",3,1,-35,-6,3,2,1);
    for(int s:new int[]{-1,1}){cube(r,"arm"+s,0,s*7,-26,0,s<0?-6:0,0,-3,6,17,6);box(r,"shoulder"+s,5,s<0?-15:7,-29,-4,8,5,8);cube(r,"leg"+s,4,s*4,-7,0,-3,0,-3,6,9,6);}
    box(r,"anchorShaft",1,12,-12,-4,3,16,3);box(r,"anchorCross",1,7,1,-5,13,3,5);box(r,"anchorTipL",5,6,-3,-5,3,5,5);box(r,"anchorTipR",5,18,-3,-5,3,5,5);
   }
   case 2 -> { // Ice shark with wedge-shaped head and jagged dorsal fins.
    box(r,"body",0,-10,-9,-17,20,17,29);box(r,"snout",1,-7,-6,-24,14,10,9);box(r,"jaw",4,-7,2,-23,14,4,8);
    for(int j=0;j<5;j++)box(r,"tooth"+j,5,-6+j*3,0,-24,2,3,2);
    box(r,"eyeL",3,-11,-5,-16,2,3,5);box(r,"eyeR",3,9,-5,-16,2,3,5);
    box(r,"dorsal",1,-2,-22,-4,4,13,10);box(r,"dorsalTip",5,-1,-25,0,2,5,5);
    for(int s:new int[]{-1,1}){cube(r,"fin"+s,2,s*9,3,-5,s<0?-15:0,-1,-2,15,3,10);}
    cube(r,"tailBase",0,0,0,12,-5,-5,0,10,10,12);cube(r,"tailFluke",2,0,0,23,-2,-15,0,4,30,7);
   }
   case 3 -> { // Coral king, crown and shoulder coral, deep-sea armored figure.
    box(r,"torso",1,-9,-32,-6,18,24,12);box(r,"abdomen",0,-6,-15,-4,12,11,8);
    box(r,"head",0,-7,-45,-6,14,13,12);box(r,"crown",5,-9,-48,-8,18,5,16);
    for(int s:new int[]{-1,0,1})box(r,"crownSpire"+s,5,s*6-2,-55-(s==0?3:0),-7,4,8+(s==0?3:0),4);
    box(r,"eyeL",3,-6,-40,-7,4,3,2);box(r,"eyeR",3,2,-40,-7,4,3,2);
    for(int s:new int[]{-1,1}){cube(r,"arm"+s,0,s*9,-30,0,s<0?-7:0,0,-4,7,22,8);box(r,"coral"+s,2,s<0?-18:9,-34,-6,9,9,10);box(r,"coralTip"+s,5,s<0?-16:11,-40,-4,4,7,5);cube(r,"leg"+s,1,s*5,-8,0,-4,0,-4,8,13,8);}
    box(r,"scepter",5,16,-22,-6,3,29,3);box(r,"scepterOrb",3,13,-29,-9,9,8,9);
   }
   case 4 -> { // Basalt colossus, lava joints and volcanic crown.
    box(r,"body",0,-13,-31,-10,26,26,20);box(r,"chest",1,-10,-27,-12,20,16,4);box(r,"core",3,-4,-24,-14,8,9,3);
    box(r,"head",0,-9,-45,-8,18,15,16);box(r,"eyeL",3,-7,-40,-9,5,3,2);box(r,"eyeR",3,2,-40,-9,5,3,2);box(r,"crest",5,-4,-52,-2,8,8,6);
    for(int s:new int[]{-1,1}){cube(r,"arm"+s,0,s*13,-30,0,s<0?-11:0,0,-6,11,25,12);box(r,"armCore"+s,5,s<0?-24:13,-16,-7,11,4,13);box(r,"horn"+s,1,s<0?-15:9,-46,-6,6,13,6);box(r,"foot"+s,1,s<0?-11:2,-5,-8,9,11,16);}
   }
   case 5 -> { // Deep-space anglerfish: luminous lure, layered jaws, long fins.
    box(r,"body",0,-13,-10,-13,26,23,23);box(r,"head",1,-11,-8,-22,22,16,10);box(r,"jaw",4,-10,4,-24,20,7,12);
    for(int j=0;j<6;j++){box(r,"toothU"+j,5,-10+j*3,-1,-23,2,6,2);box(r,"toothL"+j,5,-9+j*3,2,-25,2,4,2);}
    box(r,"eyeL",3,-14,-6,-14,3,5,5);box(r,"eyeR",3,11,-6,-14,3,5,5);
    box(r,"lureStem",2,-1,-27,-10,2,19,2);box(r,"lureBend",2,-1,-27,-22,2,2,14);box(r,"lure",3,-4,-26,-25,8,8,8);
    for(int s:new int[]{-1,1})cube(r,"fin"+s,2,s*12,2,-3,s<0?-12:0,-2,-3,12,4,14);
    cube(r,"tailBase",0,0,1,10,-4,-5,0,8,10,12);cube(r,"tailFluke",2,0,1,20,-2,-11,0,4,22,8);
   }
   case 6 -> { // Floating clockwork hourglass with mechanical rings.
    box(r,"top",1,-12,-35,-9,24,7,18);box(r,"bottom",1,-12,-4,-9,24,7,18);box(r,"glassTop",3,-9,-28,-7,18,8,14);box(r,"glassMiddle",3,-4,-20,-4,8,8,8);box(r,"glassBottom",3,-9,-12,-7,18,8,14);
    for(int s:new int[]{-1,1}){box(r,"pillar"+s,5,s<0?-13:10,-28,-8,3,24,3);box(r,"pillarBack"+s,5,s<0?-13:10,-28,5,3,24,3);cube(r,"arm"+s,1,s*12,-18,0,s<0?-11:0,-3,-4,11,6,8);box(r,"orb"+s,3,s<0?-24:18,-20,-4,6,9,8);}
    box(r,"dial",4,-8,-25,-10,16,16,3);box(r,"handV",5,-1,-23,-12,2,8,2);box(r,"handH",5,0,-16,-12,6,2,2);box(r,"eye",3,-4,-34,-10,8,3,2);
   }
   default -> { // Primordial sea dragon: crown horns, ribbed body, segmented tail and massive fins.
    box(r,"body",0,-15,-11,-12,30,25,27);box(r,"chest",1,-12,-6,-17,24,16,9);box(r,"head",0,-12,-15,-29,24,18,18);box(r,"snout",1,-9,-7,-36,18,9,9);box(r,"jaw",4,-10,3,-35,20,6,14);
    box(r,"eyeL",3,-13,-10,-25,3,5,6);box(r,"eyeR",3,10,-10,-25,3,5,6);box(r,"crown",5,-7,-20,-23,14,6,9);
    for(int s:new int[]{-1,1}){box(r,"horn"+s,5,s<0?-16:10,-28,-21,6,15,7);box(r,"hornTip"+s,1,s<0?-20:14,-32,-16,6,8,6);cube(r,"fin"+s,2,s*14,0,-3,s<0?-20:0,-3,-5,20,6,17);}
    box(r,"ridge",5,-3,-21,-8,6,11,18);
    cube(r,"tailBase",0,0,0,15,-9,-7,0,18,15,17);
    cube(r,"tailMid",1,0,0,31,-6,-5,0,12,11,15);
    cube(r,"tailTip",2,0,0,46,-2,-15,0,4,30,12);
    for(int k=0;k<5;k++)box(r,"scale"+k,5,-12+k*5,-12,-2+(k%2)*9,4,3,6);
   }
  }
  return LayerDefinition.create(mesh,256,128).bakeRoot();
 }
 @Override public ResourceLocation getTextureLocation(FrontierBoss mob){return ResourceLocation.fromNamespaceAndPath(FishingFrontier.ID,"textures/entity/"+FrontierBoss.IDS[id]+".png");}
 @Override public void render(FrontierBoss mob,float yaw,float partial,PoseStack pose,MultiBufferSource buffers,int light){
  float age=mob.tickCount+partial;float swim=(float)Math.sin(age*.14);
  for(String f:fins){ModelPart p=model.getChild(f);p.zRot=swim*.22f*(f.endsWith("-1")?-1:1);}
  for(int i=0;i<tails.size();i++)model.getChild(tails.get(i)).yRot=(float)Math.sin(age*.17-i*.65)*.20f;
  for(String a:arms)model.getChild(a).xRot=(float)Math.sin(age*.11+(a.endsWith("-1")?0:3.14))*.16f;
  pose.pushPose();pose.translate(0,(id==1||id==3||id==4||id==6?.28:.72)+Math.sin(age*.10)*.065,0);pose.mulPose(Axis.YP.rotationDegrees(180-yaw));pose.scale(-1,-1,1);
  model.render(pose,buffers.getBuffer(RenderType.entityCutoutNoCull(getTextureLocation(mob))),light,OverlayTexture.NO_OVERLAY);
  pose.popPose();super.render(mob,yaw,partial,pose,buffers,light);
 }
}
