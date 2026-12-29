"""sheet.py out.jpg img img ... [cols]: contact sheet"""
import sys; from PIL import Image
a = sys.argv[2:]; n = int(a.pop()) if a[-1].isdigit() else len(a); import os; I = [Image.open(x) for x in a if os.path.exists(x)]
import numpy as np
I = [Image.fromarray((np.array(i) / 257).astype("uint8")) if i.mode.startswith("I") else i.convert("RGB") for i in I]; w, h = I[0].size; o = Image.new("RGB", (w * n, h * -(-len(I) // n)))
for k, i in enumerate(I): o.paste(i.resize((w, h)), (k % n * w, k // n * h))
o.save(sys.argv[1], quality=92)
