import sys
from PIL import Image
files = sys.argv[2:]
ims = [Image.open(f) for f in files]
W = max(i.width for i in ims)
cols = 2
rows = (len(ims)+cols-1)//cols
hs = []
for r in range(rows):
    hs.append(max(i.height for i in ims[r*cols:(r+1)*cols]))
out = Image.new('RGB', (W*cols, sum(hs)), 'white')
y = 0
for r in range(rows):
    for c in range(cols):
        k = r*cols+c
        if k < len(ims):
            out.paste(ims[k], (c*W, y))
    y += hs[r]
scale = min(1.0, 1800/out.width)
out = out.resize((int(out.width*scale), int(out.height*scale)))
out.save(sys.argv[1])
