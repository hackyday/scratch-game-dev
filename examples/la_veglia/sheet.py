from PIL import Image
names='f0 f1 f2 f3 f4 d0 d1 d2 m0 m1 m2 fine buio j0 j1'.split()
im=Image.new('RGB',(2000,900))
for i,n in enumerate(names): im.paste(Image.open(f'img/{n}.png').convert('RGB').resize((400,300)),(i%5*400,i//5*300))
im.save('sheet.png')
