from pathlib import Path
ROOT=Path("FishingFrontier-Expanded-source")
J=ROOT/"src/main/java/dev/fishingfrontier"
p=J/"Bosses.java";s=p.read_text()
def rep(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b,1)
rep("final Set<UUID> dashHits=new HashSet<>();","final Set<UUID> dashHits=new HashSet<>(); int chain=0,pressure=0,pressureClock=0,lastAttack=-1; Vec3 pressureAt=Vec3.ZERO;")
rep("r.windup=r.recovery=r.wave=r.echo=0;r.cooldown=25;","r.windup=r.recovery=r.wave=r.echo=r.pressure=r.chain=0;r.cooldown=25;")
rep("r.windup=r.recovery=r.wave=0;m.motion(5);return;","r.windup=r.recovery=r.wave=r.echo=r.pressure=r.chain=0;m.motion(5);return;")
rep("r.transition=36;r.windup=r.recovery=r.wave=r.echo=0;r.cooldown=18;r.combo=0;","r.transition=36;r.windup=r.recovery=r.wave=r.echo=r.pressure=0;r.cooldown=8;r.chain=0;r.combo=0;r.pressureClock=0;")
rep("  if(r.echo>0){","""  // A separately telegraphed, delayed hazard forces movement in later phases.
  // Never overlap it with a new attack windup, and never move the marked point.
  if(r.pressure>0){
   if(r.pressure%4==0||r.pressure==1)ring(w,r.pressureAt,2.5,ParticleTypes.END_ROD,.18);
   if(--r.pressure==0){
    burst(w,r.pressureAt,r.id,2.5);
    for(ServerPlayer p:w.players())if(canHit(p)&&Math.abs(p.getY()-r.pressureAt.y)<2.2&&p.position().subtract(r.pressureAt).horizontalDistance()<=2.5)hit(w,r,p,damage(r)*.75f);
   }
  }
  if(r.echo>0){""")
rep("r.cooldown=r.combo>0?8:Math.max(15,35-r.phase*5);if(r.combo>0)r.combo--;","""if(r.chain>0){r.chain--;r.cooldown=5;}else r.cooldown=Math.max(9,24-r.phase*5);
    if(r.phase>=1&&r.pressureClock++%3==2&&r.echo==0&&r.pressure==0){r.pressure=25;r.pressureAt=target.position();ring(w,r.pressureAt,2.5,ParticleTypes.END_ROD,.18);}""")
rep("double speed=new double[]{.18,.24,.31,.22,.20,.29,.26,.27}[r.id]+r.phase*.035;","double speed=new double[]{.23,.29,.34,.27,.25,.34,.31,.32}[r.id]+r.phase*.045;")
rep("if(r.cooldown>0){r.cooldown--;return;}if(dist>14||Math.abs(dir.y)>5)return;","if(r.cooldown>0){r.cooldown--;return;}if(r.pressure>0||dist>16||Math.abs(dir.y)>5)return;")
rep("r.phase==0?2:r.phase==1?4:r.phase==2?5:6","r.phase==0?3:r.phase==1?4:r.phase==2?5:6")
rep("if(r.phase>=1&&m.getRandom().nextFloat()<.40f)index=m.getRandom().nextInt(choices);","""if(m.getRandom().nextFloat()<.65f)index=m.getRandom().nextInt(choices);
  if(index==r.lastAttack&&choices>1)index=(index+1+m.getRandom().nextInt(choices-1))%choices;
  r.lastAttack=index;""")
rep("r.duration=Math.max(22,a.windup()-r.phase*2);r.windup=r.duration;","r.duration=Math.max(20,a.windup()-r.phase*2);r.windup=r.duration;")
rep("if(r.phase>=2&&r.combo==0&&m.getRandom().nextFloat()<.35f)r.combo=1;","if(r.phase>=1&&r.chain==0&&r.sequence%(r.phase>=2?3:5)==0)r.chain=r.phase==3?2:1;")
rep("return new float[]{7,9,11,13,15,17,19,23}[r.id]+r.phase*2.5f;","return new float[]{9,11,13,15,17,19,21,24}[r.id]+r.phase*2.5f;")
# Clear delayed effects on phase changes; keep the warning particles and recovery.
# Boss bars communicate the exact phase and action, without changing boss health.
rep("r.bar.setName(Component.literal(Expansion.BOSSES[r.id]+\"  |  Phase \"+(r.phase+1)));","r.bar.setName(Component.literal(Expansion.BOSSES[r.id]+\"  |  Phase \"+(r.phase+1)+(r.windup>0?\"  |  \"+MOVES[r.id][r.attack].name():\"\")));")
p.write_text(s)
print("Tougher bosses: greater base damage, faster pursuit, more varied attack selection, shorter gaps and telegraphed follow-ups. HP unchanged.")
