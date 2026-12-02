import sys
from PIL import Image
prev=Image.open(sys.argv[1]); g=Image.open(sys.argv[2]); out=sys.argv[3]
s=Image.new('RGB',(1792,1344*2)); s.paste(prev,(0,0)); s.paste(g.crop((0,448,1792,1792)),(0,1344))
s.resize((448,672)).save(out,quality=80)
