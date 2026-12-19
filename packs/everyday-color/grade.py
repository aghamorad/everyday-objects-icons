from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import colorsys as c
import math, subprocess, sys, tempfile, shutil, gzip, json, uuid, re

root=Path(__file__).resolve().parent
names={
# Chosen accent, then a mask for the original material. Untargeted hues keep their identity.
'Academia':(219,'dark'), 'Administrative':(152,'olive'), 'AI Skills':(191,'neutral'),
'Archive':(179,'neutral'), 'Art World':(205,'neutral'), 'Articles and Papers':(212,'none'),
'Audio and Voice Notes':(26,'warm'), 'Audiobooks':(30,'warm'), 'Backups':(157,'olive'),
'Banking and Investments':(163,'cool'),'BeatSaver':(15,'warm'),'Books':(222,'cool'),
'Benign Monster Press':(350,'red'),'C3PO':(38,'warm'),'Comics':(21,'warm'),
'Contacts Backups':(211,'cool'),'Cross-Institution Verification':(154,'olive'),
'CV':(218,'cool'),'Decals':(301,'neutral'),'Desktop':(187,'neutral'),
'Documents':(209,'cool'),'Downloads':(221,'neutral'),'Drama':(346,'red'),
'Education and Degree Verification':(222,'cool'),'Family and Legal Records':(28,'warm'),
'Favorite Screenshots':(176,'neutral'),'Film Projects':(222,'dark'),'Fonts':(273,'neutral'),
'Graphic Designs':(35,'none'),'Home':(32,'warm'),'Housing and Property':(197,'dark'),
'Identity and Immigration':(346,'red'),'Iranian Securities':(154,'neutral'),
'Local Models':(183,'dark'),'Medical and Veterinary':(159,'dark'),'Medical':(210,'cool'),
'Movie Treatments':(28,'warm'),'Movies':(220,'none'),'Music':(192,'cool'),
'Novels and Long Fiction':(13,'warm'),'Obsidian Crystal Notebook':(283,'red'),
'Obsidian Notes':(280,'red'),'Periodicals':(191,'cool'),'Photos':(192,'neutral'),
'Plans and Design':(219,'cool'),'Poetry Drafts':(18,'warm'),'Poetry by Poets':(351,'red'),
'Posters':(356,'none'),'Projects':(153,'olive'),'Publishing':(25,'warm'),
'Purchases and Transactions':(151,'olive'),'Read Next':(29,'warm'),'Receipts':(174,'neutral'),
'Rentals':(218,'neutral'),'Research':(184,'neutral'),'Scans':(214,'neutral'),
'Scratch':(36,'warm'),'Screenshots':(279,'neutral'),'Shared':(173,'neutral'),
'Short Fiction':(12,'warm'),'Shortcuts':(220,'dark'),'Solar Investment':(222,'cool'),
'Sticker Packs':(11,'none'),'Submissions':(189,'neutral'),'Syllabuses':(32,'warm'),
'TV Projects':(272,'dark'),'Tajrobeh Magazine':(348,'red'),'Taxes':(36,'warm'),
'To Tend To':(29,'warm'),'Tools':(196,'dark'),'Translation':(213,'neutral'),
'Veterinary':(154,'dark'),'Wallpapers':(216,'none'),'Web Archives and Collections':(149,'olive'),
'Writing':(23,'warm'),
}
def smooth(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)))
    return t*t*(3-2*t)
def near(h,d,r):
    return 1-smooth(r*.47,r,abs((h-d+180)%360-180))
def transform(r,g,b,target,mask):
    h,l,s=c.rgb_to_hls(r,g,b); deg=h*360
    # Deep color in materials rather than yellow highlights or blue shadows everywhere.
    body=smooth(.075,.2,l)*(1-smooth(.60,.87,l))
    chroma=smooth(.045,.23,s)
    sat=s+(1-s)*chroma*body*.25
    dl=.045*math.sin(math.pi*l)**1.6+.022*smooth(.35,.72,l)*(1-smooth(.80,1,l))
    w=0
    if mask=='olive': w=near(deg,77,53)*chroma*.90
    if mask=='warm': w=near(deg,39,35)*chroma*.63*(1-smooth(.57,.79,l))
    if mask=='cool': w=near(deg,205,58)*chroma*.83
    if mask=='red': w=max(near(deg,350,55),near(deg,325,36))*chroma*.80
    if mask=='dark': w=(1-smooth(.20,.62,s))*(1-smooth(.33,.60,l))*.89
    if mask=='neutral': w=(1-smooth(.19,.51,s))*smooth(.15,.31,l)*(1-smooth(.57,.77,l))*.84
    w*=body
    if mask in ('dark','neutral'):
        base=c.hls_to_rgb(h,min(1,l+dl),min(.88,sat))
        sat2=max(.35,min(.62,sat+.24))
        tint=c.hls_to_rgb(target/360,min(1,l+dl+w*.06),sat2)
        return tuple(a+(b-a)*w for a,b in zip(base,tint))
    # Interpolate the hue in the smaller arc, then tint gray by the desired material color.
    arc=((target-deg+180)%360-180)
    nh=(deg+arc*max(w,0))%360
    sat=min(.88,sat+w*.18)
    return c.hls_to_rgb(nh/360,min(1,l+dl+w*.029),sat)

def lut(target,mask,p):
    # 4096-point color lookup table, 16 levels per RGB channel.
    b=bytearray()
    for z in range(16):
        for y in range(16):
            for x in range(16):
                for q in transform(x/15,y/15,z/15,target,mask): b+=round(q*65535).to_bytes(2,'big')
    p.write_bytes(b'P6\n64 64\n65535\n'+b)
def run(src,out,temp):
    target,mask=names.get(src.stem,(0,'none'))
    l=temp/f'{src.stem}.ppm'; lut(target,mask,l)
    # Operate on RGB only, retaining the original alpha channel pixel for pixel.
    subprocess.run(['magick',str(src),'-colorspace','sRGB','-channel','RGB',str(l),'-hald-clut','+channel','-strip','-define','png:compression-level=6','PNG32:'+str(out)],check=True)
def main():
    source=root/'Source Icons'
    output=root/'Colored Icons'; output.mkdir(exist_ok=True)
    icons=sorted(source.glob('*.png'))
    assert len(icons)==76,len(icons)
    chosen=set(sys.argv[1:])
    todo=[p for p in icons if not chosen or p.stem in chosen]
    with tempfile.TemporaryDirectory() as temp, ThreadPoolExecutor(5) as pool:
        list(pool.map(lambda p:run(p,output/p.name,Path(temp)),todo))
if __name__=='__main__': main()
