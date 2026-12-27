from PIL import Image
import numpy as np
for name in ['road-original','road-hex']:
 x=np.asarray(Image.open(name+'.png').convert('L'),float)
 print(name,'mean',round(x.mean(),2),'SD',round(x.std(),2))
 for k in (0,1):
  for d in (239,240,241):
   a,b=(x[d:],x[:-d]) if k==0 else (x[:,d:],x[:,:-d])
   print('yx'[k],d,round(np.corrcoef(a.flatten(),b.flatten())[0,1],4))
