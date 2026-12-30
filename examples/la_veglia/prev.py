import io,zipfile,json
from PIL import Image
z=zipfile.ZipFile('La_Veglia.sb3');pj=json.loads(z.read('project.json'))
def get(t,n):
    t=[x for x in pj['targets'] if x['name']==t][0];c=[c for c in t['costumes'] if c['name']==n][0]
    return Image.open(io.BytesIO(z.read(c['md5ext']))).convert('RGBA')
def comp(bg,layers):
    im=get('Stage',bg)
    for l in layers: im.alpha_composite(get(*l))
    return im.resize((480,360))
out=Image.new('RGBA',(1440,360))
for i,x in enumerate([comp('f2',[('Testo','titolo')]),comp('f0',[('Testo','regole')]),comp('f1',[('Orologio','o2'),('Fiammiferi','n3'),('Cera','c3'),('Frecce','a2')])]): out.paste(x,(i*480,0))
out.save('prev.png')
