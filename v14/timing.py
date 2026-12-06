from pathlib import Path
import re
p=Path("FrontierBosses-source/src/main/java/dev/frontierbosses/Bosses.java")
s=p.read_text()
# Restore generous anticipation windows while keeping the 1.0.2
# health, damage, pursuit and 3D collision calculations intact.
s,n=re.subn(r'mv\(("[^"]+"),([A-Z]+),(\d+),(\d+),([0-9.]+)\)',lambda m:'mv('+m[1]+','+m[2]+','+str(max(28,round(int(m[3])*1.55)))+','+str(max(17,round(int(m[4])*1.40)))+','+m[5]+')',s)
assert n>=49,n
def rep(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b,1)
rep("r.duration=Math.max(14,a.windup()-r.phase);","r.duration=Math.max(26,a.windup()-r.phase);")
rep("r.cooldown=3;}else r.cooldown=Math.max(4,13-r.phase*3);","r.cooldown=12;}else r.cooldown=Math.max(14,26-r.phase*4);")
rep("r.pressure=25;","r.pressure=38;")
rep("r.echo=24;","r.echo=36;")
# The dash moves for its actual duration, not during the whole recovery.
# A longer recovery leaves a safe punish window after the charge.
rep("r.duration=a.kind()==DASH?Math.min(11,a.recovery()-3):18;","r.duration=a.kind()==DASH?Math.min(16,a.recovery()-6):24;")
# Royal Pursuit and other charges stay locked on the initial warning direction.
# Replace the repeated expanding double rings with two small bursts (14 particles total).
rep("if(r.transition%3==0){double rad=1+(28-r.transition)*.22;ring(w,m.position(),rad,particle(r.id),r.transition*.05);ring(w,m.position(),rad,ParticleTypes.END_ROD,1);}","""if(r.transition==28||r.transition==1){
    Vec3 c=m.getBoundingBox().getCenter();
    w.sendParticles(particle(r.id),c.x,c.y,c.z,r.transition==28?8:6,.4,.35,.4,.025);
   }""")
p.write_text(s)
print("All boss attacks now give longer telegraphs and recovery; health, damage, movement and 3D aiming preserved.")
