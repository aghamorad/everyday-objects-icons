from pathlib import Path
import html, re, json, zlib, struct, gzip, shutil, uuid
from concurrent.futures import ThreadPoolExecutor

root=Path(__file__).resolve().parent
ink='#42374d'; white='#fffbdc'; shade='#777083'; paper='#e3dcd5'
pal={
'yellow':('#777330','#b6a144','#fff18a','#efbc76','#fffdd0'),
'blue':('#34446f','#557bbb','#9bd9ff','#668cdb','#e2f6ff'),
'rose':('#6e3d58','#ac577c','#ffabc2','#e77b91','#ffe4e8'),
'green':('#365b49','#58825a','#b9df87','#83b27a','#ebf8c2'),
'purple':('#50416f','#8063a2','#dcbafa','#ad89d2','#f5e9fd'),
'orange':('#805137','#ad7940','#ffc487','#e39558','#ffe8bd'),
'teal':('#355c61','#568f8d','#a6ddd0','#70b7b0','#e1f8ec'),
}
# Custom hand-plotted 9x9 and 11x9 pixel silhouettes. No app artwork is embedded.
marks={
'doc':'..#####../..#...#../..#...#../..#####../..#....../..####.../..#....../..#####../.........',
'book':'.###.###./#...#...#/#...#...#/#.#.#.#.#/#...#...#/#...#...#/#...#...#/.###.###./....#....',
'music':'....#####/....#...#/....#...#/....#...#/....#...#/...##..##/..###.###/..##..##./.........',
'play':'...#...../...##..../...###.../...####../...#####./...####../...###.../...##..../...#.....',
'photo':'#########/#....##.#/#....##.#/#.......#/#..#....#/#.###.#.#/#####.###/#########/.........',
'pen':'......##./.....####/....####./...####../..####.../..###..../.###...../.##....../.########',
'code':'........./...#.#.../..#..##../.#....##./#......#./.#....##./..#..##../...#.#.../.........',
'bolt':'.....###./....###../...###.../..#####../.######../....##.../...##..../..##...../..#......',
'box':'..#####../.#######./#########/#..###..#/#...#...#/#.......#/#.......#/.#######./..#####..',
'star':'....#..../....#..../...###.../#########/..#####../..#####../.###.###./.##...##./.........',
'grid':'###...###/###...###/###...###/........./........./........./###...###/###...###/###...###',
'net':'...###.../.##...##./##.....##/#..###..#/.##...##./..#.#.#../...###.../....#..../.........',
'lock':'...###.../..#...#../..#...#../.#######./.#######./.###.###./.###.###./.#######./.........',
'chat':'.#######./#########/#.......#/#.#.#.#.#/#.......#/#########/.#######./..##...../..#......',
'cloud':'....###../...#####./..######./.########/#########/#########/#########/.#######./.........',
'terminal':'........./..#....../...#...../....#..../...#...../..#..####/........./........./.........',
'bot':'.#.....#./.#######./#########/##.###.##/#########/###...###/#########/.#######./.........',
'film':'#########/##.#.#.##/#########/#.......#/#.......#/#.......#/#########/##.#.#.##/#########',
'cut':'##.....##/#.#...#.#/.##...##./..##.##../...###.../....#..../...#.#.../..#...#../.#.....#.',
'disc':'..#####../.#######./#########/###...###/###.#.###/###...###/#########/.#######./..#####..',
'mic':'...###.../..#####../..#####../#.#####.#/#.#####.#/.##...##./..#####../....#..../..#####..',
'mail':'#########/#.......#/##.....##/#.#...#.#/#..#.#..#/#...#...#/#.......#/#########/.........',
'calendar':'..#...#../#########/#########/#.......#/#.##.##.#/#.##.##.#/#.......#/#########/.........',
'brush':'......##./.....###./....###../...###.../..###..../.###...../.##....../###....../##.......',
'lens':'..#####../.#.....#./#..###..#/#.#...#.#/#.#...#.#/#..###..#/.#.....#./..#####../.........',
'cube':'...###.../.##...##./#..###..#/###...###/#..###..#/#...#...#/.#..#..#./..#.#.#../...###...',
'sheet':'#########/#..#....#/#########/#..#....#/#########/#..#....#/#########/........./.........',
'wand':'......#../.....###./..#...#../.###...../..#..#.../....###../...###.../..###..../.###.....',
'game':'........./.#######./#########/##.######/#...##.##/##.####.#/###...###/##.....##/.........',
'bookend':'###.##.##/###.##.##/###.##.##/#.#.##.##/###.##.##/###.##.##/###.##.##/........./#########',
'heart':'.##...##./####.####/#########/#########/.#######./..#####../...###.../....#..../.........',
'key':'..###..../.##.##.../.##.##.../..###..../...###.../....###../.....###./......###/.......##',
'archive':'#########/#########/........./#########/#.......#/#..###..#/#.......#/#########/.........',
'globe':'..#####../.#..#..#./#...#...#/#...#...#/#########/#...#...#/#...#...#/.#..#..#./..#####..',
}
sets={
'Folders':[
('Documents','yellow','doc'),('Downloads','blue','box'),('Projects','purple','cube'),('Academia','blue','book'),('Work','teal','box'),('Apps','blue','grid'),('Graphic Design','rose','brush'),('Movies Made','purple','film'),('Movies','blue','play'),('Television','teal','play'),('Theater','rose','star'),('Books','orange','bookend'),('Audiobooks','purple','mic'),('Music','rose','music'),('Photos','green','photo'),('Writing','yellow','pen'),('Archives','orange','archive'),('Backups','green','lock'),('Notes','yellow','pen'),('Desktop','blue','star'),('Favorites','rose','heart')],
'Apps':[
('Finder','blue','lens'),('Safari','blue','globe'),('Google Chrome','green','globe'),('IconJar','orange','grid'),('Photoshop','blue','brush'),('InDesign','rose','doc'),('Blender','orange','cube'),('DaVinci Resolve','purple','film'),('Final Draft','teal','pen'),('IINA','blue','play'),('VLC','orange','play'),('HandBrake','green','cut'),('GarageBand','orange','music'),('Obsidian','purple','cube'),('Zotero','rose','book'),('Calibre','green','bookend'),('Word','blue','doc'),('Excel','green','sheet'),('Xcode','blue','code'),('Unity','teal','cube'),('Terminal','purple','terminal'),('ChatGPT','green','chat'),('Gemini','blue','star'),('Hermes','orange','bot'),('Local Models','purple','bot'),('Happ','teal','net'),('Shadowrocket','purple','bolt'),('Windscribe','blue','lock'),('ZLT X28','green','net'),('Telegram','blue','mail'),('WhatsApp','green','chat'),('PS5','blue','game')],
'Devices':[
('External Drive','teal','disc'),('Macintosh HD','blue','disc'),('Memory Card','purple','sheet'),('Network Drive','green','net'),('Cloud Storage','blue','cloud'),('Encrypted Drive','orange','key')],
}
def build(entry):
    group,(name,color,mark)=entry
    dark,mid,light,warm,hit=pal[color]
    pixels={}
    def box(x,y,w,h,c):
        for yy in range(y,y+h):
            for xx in range(x,x+w): pixels[xx,yy]=c
    def poly(points,c):
        ps=list(zip(points,points[1:]+points[:1]))
        for y in range(32):
            for x in range(32):
                a,b=x+.5,y+.5
                if sum((y1>b)!=(y2>b) and a<(x2-x1)*(b-y1)/(y2-y1)+x1 for ((x1,y1),(x2,y2)) in ps)%2: pixels[x,y]=c
    def symbol(x,y,c):
        for j,row in enumerate(marks[mark].split('/')):
            for i,v in enumerate(row):
                if v=='#':box(x+i,y+j,1,1,c)
    if group=='Folders':
        poly([(3,26),(4,9),(6,7),(13,7),(16,10),(27,10),(29,12),(29,27),(5,29)],dark)
        poly([(5,24),(5,10),(7,8),(13,8),(16,11),(27,11),(28,13),(28,25)],mid)
        box(6,9,7,1,hit);box(5,10,1,6,light)
        poly([(8,17),(8,10),(19,3),(27,12),(27,20)],shade)
        poly([(9,17),(9,10),(19,4),(26,12),(26,19)],white)
        for j in range(3):
            box(16+j,9+j*2,5,1,['#345b99','#5d83b0','#8a98ac'][j])
        poly([(2,15),(28,15),(30,17),(29,27),(27,29),(5,29),(3,27)],dark)
        poly([(3,16),(28,16),(29,17),(28,26),(26,28),(5,28),(4,26)],light)
        box(4,16,23,1,hit);box(4,17,1,9,hit)
        for y in range(19,28):
            for x in range(5,28):
                if (x,y) in pixels and pixels[x,y]==light and (x%2==y%2) and ((x*13+y*17)%11<((y-18)//2+(x-4)//9)): box(x,y,1,1,warm)
        box(6,27,20,1,warm)
        if name!='Documents':
            box(10,18,11,9,light)
            symbol(11,18,dark)
        else:
            box(14,18,4,1,hit)
    else:
        pc=[(6,4),(24,4),(26,5),(29,8),(29,24),(26,28),(23,29),(7,29),(3,26),(3,9)]
        poly(pc,dark)
        poly([(6,5),(24,5),(27,7),(28,9),(28,23),(25,27),(7,27),(4,25),(4,9)],light)
        box(7,5,16,1,hit);box(5,8,1,15,hit)
        poly([(6,10),(8,8),(23,8),(26,10),(26,22),(24,24),(8,24),(6,22)],mid)
        poly([(7,10),(8,9),(23,9),(25,11),(25,21),(23,23),(8,23),(7,21)],ink)
        for y in range(11,23):
            for x in range(8,25):
                if (x,y) in pixels and pixels[x,y]==ink and x%2==y%2 and x+y>34: box(x,y,1,1,dark)
        symbol(12,13,mid);symbol(11,12,hit)
        box(9,25,7,1,warm);box(23,25,2,1,'#ffec82');box(25,25,1,1,mid)
        if group=='Devices':
            box(4,7,24,3,dark);box(6,8,17,1,mid);box(24,8,2,1,'#d6ef8b')
            box(9,28,14,1,warm)
    joined={}
    for y in range(32):
        x=0
        while x<32:
            c=pixels.get((x,y))
            if c is None: x+=1; continue
            e=x+1
            while pixels.get((e,y))==c:e+=1
            joined.setdefault(c,[]).append(f'M{x} {y}h{e-x}v1H{x}z')
            x=e
    paths=''.join(f'<path fill="{c}" d="{"".join(s)}"/>' for c,s in joined.items())
    return group,name,pixels,f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32" shape-rendering="crispEdges"><title>{html.escape(name)}</title><desc>Mac Pixel Icons, {group}, {color}, {mark}</desc>{paths}</svg>\n'
def main():
    entries=[(g,e) for g,es in sets.items() for e in es]
    def write(ent):
        g,n,pixels,svg=build(ent)
        for ext in ('SVG','PNG'):(root/ext/g).mkdir(parents=True,exist_ok=True)
        s=root/'SVG'/g/(n+'.svg')
        s.write_text(svg)
        o=root/'PNG'/g/(n+'.png')
        def chunk(t,data):
            return struct.pack('!I',len(data))+t+data+struct.pack('!I',zlib.crc32(t+data))
        scale=16
        def rgba(x,y):
            c=pixels.get((x,y))
            return bytes.fromhex(c[1:]+'ff') if c else bytes(4)
        scan=b''.join((b'\0'+b''.join(rgba(x,y)*scale for x in range(32)))*scale for y in range(32))
        o.write_bytes(bytes.fromhex('89504e470d0a1a0a')+chunk(b'IHDR',struct.pack('!IIBBBBB',512,512,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(scan,9))+chunk(b'IEND',b''))
        return {'name':n,'group':g,'svg':str(s.relative_to(root)),'png':str(o.relative_to(root))}
    with ThreadPoolExecutor(8) as ex: rows=list(ex.map(write,entries))
    (root/'index.json').write_text(json.dumps(rows,indent=2)+'\n')
def iconjar(rows):
    title='Mac Pixel Icons'
    jar=root/(title+'.iconjar')
    (jar/'icons').mkdir(parents=True,exist_ok=True)
    # Package structure verified against IconJar 2.11.4 native export.
    uid=lambda x:str(uuid.uuid5(uuid.NAMESPACE_URL,'mac-pixel-icons/'+x)).upper()
    stamp='2026-12-19 12:00:00'
    sid=uid(title)
    m={'meta':{'version':2,'build':{'version':'50604','build':'2.11.4'},'date':stamp},
       'sets':{sid:{'date':stamp,'licence':'','name':title,'sort':0,'identifier':sid}},
       'licences':{},'groups':{},'items':{}}
    for row in rows:
        n,g=row['name'],row['group']
        fn=re.sub('[^a-z0-9]+','-',n.lower()).strip('-')+'.png'
        iid=uid(g+'/'+n)
        shutil.copyfile(root/row['png'],jar/'icons'/fn)
        m['items'][iid]={'height':512,'width':512,'date':stamp,'identifier':iid,
          'parent':sid,'file':fn,'type':1,'unicode':'','tags':g+',Pixel Art,Retro Mac','name':n}
    (jar/'META').write_bytes(gzip.compress(json.dumps(m).encode(),mtime=0))
if __name__=='__main__':
    main()
    iconjar(json.loads((root/'index.json').read_text()))
