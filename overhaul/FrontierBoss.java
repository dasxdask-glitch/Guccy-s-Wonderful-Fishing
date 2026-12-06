package dev.fishingfrontier;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.Level;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class FrontierBoss extends Monster {
    public static final String[] IDS={"river_guardian","sunken_captain","frostjaw","drowned_king","magma_colossus","void_angler","timekeeper","primordial_leviathan"};
    static final float[] WIDTH={1.8f,1.3f,2.4f,1.6f,2.2f,2.0f,1.7f,3.8f};
    static final float[] HEIGHT={1.5f,2.6f,1.5f,3.0f,3.0f,2.0f,2.8f,2.7f};
    public static final DeferredRegister<EntityType<?>> TYPES=DeferredRegister.create(Registries.ENTITY_TYPE,FishingFrontier.ID);
    public static final List<Supplier<EntityType<FrontierBoss>>> BOSSES=new ArrayList<>();
    static {
        for(int i=0;i<IDS.length;i++){
            int id=i;
            BOSSES.add(TYPES.register(IDS[id],()->EntityType.Builder.<FrontierBoss>of(FrontierBoss::new,MobCategory.MONSTER)
                .sized(WIDTH[id],HEIGHT[id]).clientTrackingRange(12).fireImmune().build(FishingFrontier.ID+":"+IDS[id])));
        }
    }
    static void register(IEventBus bus){TYPES.register(bus);bus.addListener(FrontierBoss::attributes);}
    static void attributes(EntityAttributeCreationEvent event){
        for(int i=0;i<BOSSES.size();i++)event.put(BOSSES.get(i).get(),Monster.createMonsterAttributes()
            .add(Attributes.MAX_HEALTH,Math.min(1000,Expansion.BOSS_HP[i]))
            .add(Attributes.ATTACK_DAMAGE,5+i)
            .add(Attributes.MOVEMENT_SPEED,.24)
            .add(Attributes.KNOCKBACK_RESISTANCE,.85)
            .add(Attributes.FOLLOW_RANGE,64).build());
    }
    public FrontierBoss(EntityType<? extends Monster> type,Level world){super(type,world);setPersistenceRequired();setNoGravity(true);}
    public int variant(){for(int i=0;i<BOSSES.size();i++)if(getType()==BOSSES.get(i).get())return i;return 0;}
    @Override protected void registerGoals(){}
    @Override public boolean canBreatheUnderwater(){return true;}
    @Override public boolean removeWhenFarAway(double distance){return false;}
    @Override public void tick(){
        setNoGravity(true);
        super.tick();
        if(!level().isClientSide&&isAlive())Bosses.update(this);
    }
}
