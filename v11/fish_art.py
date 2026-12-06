from pathlib import Path
from PIL import Image,ImageDraw
import json
ROOT=Path("FishingFrontier-Expanded-source")
AS=ROOT/"src/main/resources/assets/fishingfrontier"
ITEM=AS/"textures/item"
def rgb(s):return tuple(bytes.fromhex(s))
def mix(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
def shade(a,t):return tuple(max(0,min(255,round(x*t))) for x in a)
# Original hand-placed native-pixel anatomy. Rows are x-offset:pixel-run.
# O=back edge, S=shadow, B=body, H=lit back, A=belly, C=belly highlight,
# F/f=fin edge and membrane, G=gill, E=eye, W=eye highlight, M=marking.
forms={
"trout":"""
10:OOOO
8:OOHHBO
6:OOHHBWEO
5:OFHBBBGBO
4:OFHBBGAAO
4:OHBBGACCO
3:OHBBACCO
3:OBBACCOf
2:OBACCOFf
1:FBAAOFf
0:FfBAO
1:FfBO
1:FfO
0:FF
""",
"perch":"""
8:FF
7:FfF
6:FfffF
5:FfFHHOOO
5:OHHBBHOO
4:OHMBBBWEO
3:OHHMBBGBO
3:OBBMBBGACO
2:OBBBMGAACO
2:OABMBBACO
1:FABBBACO
0:FfAAOOFf
1:FfOOFF
1:FF
""",
"carp":"""
9:FFF
7:FFfF
6:OFffFOO
5:OHHHHBBO
4:OHHBBBWEO
3:OHBBBBGBO
3:OHBBBBGAACO
2:OBBBMBAACCO
2:OBBMBAAACCO
1:OBBAAACCO
0:FfBAACOOF
1:FfBOOFf
1:FfOF
0:FF
""",
"slender":"""
11:OOO
9:OOHHBO
7:OOHHBWEO
6:OHHBBGACO
5:OHBBGACCO
4:OHBBACCO
3:OHBBACO
2:OBBACO
1:OBACO
0:FBAO
0:FfBO
1:FfO
0:FF
""",
"pike":"""
10:OOOOO
8:OOHHBWEO
6:OOHHBGBBO
5:OHHBBGAAOO
4:OHBBBGACCO
3:OHBBMACO
2:OBBMACO
2:OBMACO
1:OBACO
0:FBAOOF
0:FfBOF
1:FF
""",
"bluegill":"""
8:FF
7:FfF
6:FffFO
5:OFfHHOO
4:OHBHHBWEO
3:OHBBMBGBO
2:OHBMBBGAAO
2:OBBMBAACCO
2:OBBBMAACCO
1:OBBAAACCO
0:FfBAACOOF
1:FfBOOFf
1:FF
""",
"cat":"""
9:OOOO
7:OOHHBBO
5:OOHBBBWEO
4:OHBBBBGBBO
3:OHBMBGAAOO
3:OBBMBAACOF
2:OBBBAACOFFf
2:OBBAACOF
1:OBACOO
0:FBAOFf
0:FfBO
1:FF
""",
"mud":"""
9:OOOO
7:OOHHBBO
5:OOHHBWEO
4:OHHBBGAAO
3:OHBBMGACCO
2:OBBMBAACCO
2:OBBBMAACO
1:OBBAACOOF
0:FfBAOOFf
1:FfOOF
1:FF
""",
"clown":"""
8:FFF
7:FffF
6:OHFfFOOO
5:OHHHBBBO
4:OHMMBBWEO
3:OHMMBBGBO
3:OBBMMBGACO
2:OBBBMMBAACO
2:OBBMMBAACO
1:OBMAACCO
0:FfBAAOOF
1:FfOOFf
1:FF
""",
"lion":"""
9:F
7:FF
5:F.FfF
4:FfFfFFOO
4:OFfHHBBO
3:OHMBMBWEO
2:OHBMBMGBO
2:OBMBMBGACO
1:OBMBMBAACO
1:OBMBBAACO
0:FfBAACOOF
0:FfBOOFfF
1:FfOFF.fF
0:FF
""",
"sword":"""
12:..OO
10:OOHSO
8:OOHHBWEO
6:FOHHBBGBOO
5:FfHHBBGACO
4:OHBBGACCO
3:OHBBACCO
2:OBBACOF
2:OBACOFf
1:OBACO
0:FBAO
0:FfBO
1:FF
""",
"eel":"""
10:OOOO
9:OHHBWEO
9:OHBBGBO
9:OBBGACO
8:OBMACO
7:OBMACO
6:OBBACO
4:OOHBACO
3:OHHBACO
2:OHBBACO
1:OBBACO
1:OBACO
0:FBAO
0:FfO
""",
"ray":"""
8:OO
6:OOHBOO
4:OOHHBBBO
2:OOHHBBWEOO
1:OHHHBBGABBO
0:OHHBMBGAACBO
1:OBBMBBAACCO
2:OBBBBAACCO
3:OABAACCO
4:OABACO
3:OBACO
2:OBO
1:OBO
0:OO
""",
"moon":"""
8:FFF
6:FfFfFO
5:OFfHHOOO
4:OHHHBBBO
3:OHBBBBWEO
2:OHBBBBGBO
2:OHBMMBGACO
1:OBBMMBAACCO
1:OBBBMBAACCO
1:OBBAAACCO
0:FfBAACOOF
1:FfBOOFf
1:FF
""",
"sturgeon":"""
11:OO
9:OOHHBO
7:OOHHBWEO
5:FOHHMBGBO
4:OFHMBMGAAO
3:OHMBMBACCO
2:OBMBMAACCO
2:OBMBBAACO
1:OBMAACOOF
0:FfBAOOFf
0:FfBOOF
1:FF
""",
"koi":"""
8:FFF
7:FffF
6:OFfHHOOO
5:OHHHBBBO
4:OHMMBBWEO
3:OHMMBBGBO
2:OBBMBBGACO
2:OBBBMMBAACO
1:OBBMMBAACO
1:OBMAACCOF
0:FfBAAOOFf
0:FfBOOFF
1:FF
""",
"dragon":"""
10:F.FF
9:FfFfFO
8:OHHHBWEO
8:OHMBBGBO
8:OBMBGAAO
7:OBMBAACO
6:OBMBBACO
4:OOHBBACO
3:OHMBBACOF
2:OHBBACOFf
1:OBBACO
0:FBAOO
0:FfBO
1:FF
""",
"titan":"""
8:F.FF
7:FfFfF
5:FOHHHOOO
4:OFHHBBBO
3:OHMBBBWEO
2:OHMBBBGBO
1:OHBBMBGAACO
1:OBMBMBAACCO
1:OBBBMBAACCO
0:FBAAAACCOF
0:FfBAAOOFf
1:FfOOFF
0:FF
""",
"phoenix":"""
9:F
7:FfF
5:FfFfFOOO
4:OFfHHBBO
3:OHMBBBWEO
2:OHMBBBGBO
2:OBMBMBGACO
1:OBBBMBAACCO
1:OBBMAACCOF
0:FfBAACOOFfF
0:FfBOOFfF
0:FfOFF
1:FF
"""
}
# Use the existing species palettes, but the new sprites do not reuse old geometry.
source=Path("overhaul/art.py").read_text();data=source.split('DATA="""',1)[1].split('"""',1)[0].strip().splitlines()
for row in data:
 name,form,back,belly,fin,mark,pattern=row.split();back,belly,fin,mark=map(rgb,(back,belly,fin,mark))
 # Richer midtones, bright controlled highlights and neutral dark contours.
 edge=mix(shade(back,.53),(40,32,31),.26);base=mix(back,belly,.30)
 colors={"O":edge,"S":shade(base,.72),"B":base,"H":mix(back,belly,.55),"A":mix(belly,back,.18),"C":mix(belly,(255,249,224),.23),"F":mix(shade(fin,.56),edge,.32),"f":mix(fin,belly,.19),"G":shade(base,.70),"E":(32,26,27),"W":(239,235,216),"M":mark}
 im=Image.new("RGBA",(16,16));px=im.load();rows=forms[form].strip().splitlines();dy=(16-len(rows))//2
 for y,line in enumerate(rows):
  x,run=line.split(":");x=int(x)
  for off,k in enumerate(run):
   if k==".":continue
   xx=x+off;yy=y+dy
   if not (0<=xx<16 and 0<=yy<16):continue
   c=colors[k]
   if k=="M":
    if pattern in ("plain","moon"):c=base
    elif pattern=="stripe":c=mix(back,mark,.70)
    elif pattern=="band":c=mix(mark,belly,.12)
    elif pattern=="koi":c=mark
    else:c=mix(base,mark,.48)
   if pattern=="rainbow" and k=="G":c=mix(mark,base,.20)
   if pattern in ("lightning","crystal") and k=="H" and (xx+yy)%5==0:c=mix(mark,belly,.22)
   if pattern=="spot" and k=="B" and (xx+yy*2)%7==0:c=mix(back,mark,.65)
   px[xx,yy]=(*c,255)
 # Explicitly place whiskers for the catfish and an elongated bill for swordfish.
 d=ImageDraw.Draw(im)
 if form=="cat":
  d.line([(12,5+dy),(15,6+dy)],fill=(*shade(belly,.75),255));d.point((14,8+dy),fill=(*shade(belly,.67),255))
 if form=="sword":d.line([(13,2+dy),(15,0+dy)],fill=(*shade(back,.82),255))
 im.save(ITEM/(name+".png"))
# The two utility items were previously generic gemstones. New recognizable leather objects.
def sprite(id,rows,colors):
 im=Image.new("RGBA",(16,16));px=im.load()
 for y,row in enumerate(rows.strip().splitlines()):
  x,run=row.split(":");x=int(x)
  for off,k in enumerate(run):
   if k!="." and x+off<16:px[x+off,y+1]=(*rgb(colors[k]),255)
 im.save(ITEM/(id+".png"))
sprite("fish_bag","""
5:OOOOO
4:OHHHHBO
4:OBBBBBO
5:OCCCO
4:OHHBBO
3:OHHBBBO
2:OHHBBBBO
2:OBBBBBBOO
2:OBBBBCBBO
2:OBBBBBOBO
3:OBBBBBBO
4:OOOOOO
""",{"O":"493524","H":"bc8f55","B":"9d7042","C":"d4c195"})
sprite("tackle_box","""
5:OOOOO
4:OHBBBO
2:OOOOOOOOOOO
1:OHHHHHHHHHBO
1:OHBBBBBBBBBO
1:OCCCCCCCCCCO
1:OBBBBGGBBBBO
1:OBBBBGGBBBBO
1:OBBBBBBBBBBO
2:OBBBBBBBBBO
3:OOOOOOOOO
""",{"O":"3b3028","H":"c49c64","B":"876449","C":"685344","G":"d0bd8e"})
sprite("minnow_bait","""
10:OOO
8:OOHBEO
7:OHBGCO
6:OBBCCO
5:OBBCO
4:OBCO
3:OBCO
2:OFO
1:FF
""",{"O":"414d54","H":"93a8a1","B":"6f8e93","E":"28262a","G":"56727b","C":"c2c9b8","F":"829b8f"})
# Output the actual sprite sheets separately by module; label visible items only.
def sheet(dir,out):
 paths=sorted(dir.glob("*.png"));columns=12;w=columns*96;h=((len(paths)+columns-1)//columns)*82
 im=Image.new("RGB",(w,h),(212,212,212));d=ImageDraw.Draw(im)
 for i,p in enumerate(paths):
  x=i%columns*96;y=i//columns*82;icon=Image.open(p).convert("RGBA").resize((48,48),Image.Resampling.NEAREST);im.paste(icon,(x+24,y+3),icon)
  words=p.stem.split("_");lines=[""]
  for word in words:
   if len(lines[-1])+len(word)>14 and lines[-1]:lines.append("")
   lines[-1]+=(" " if lines[-1] else "")+word
  for j,line in enumerate(lines[:2]):d.text((x+3,y+53+j*11),line,fill=(32,32,32))
 im.save(out)
sheet(ITEM,"fishing-frontier-textures.png")
sheet(Path("FrontierBosses-source/src/main/resources/assets/frontierbosses/textures/item"),"frontier-bosses-textures.png")
print("New original diagonal fish sprites and separate actual texture sheets.")
