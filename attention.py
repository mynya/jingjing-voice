# Author: 萌音nya (Bilibili: https://space.bilibili.com/548945918)
# Repo:   https://github.com/mynya/jingjing-voice (非商业转载须附作者与仓库地址)
from pathlib import Path
import sys,torch,json
def apply_attention(g,weights,scale=1.0):
 """Merge adapter into the in-memory CPU copy only, before inference."""
 from safetensors.torch import load_file
 v=load_file(str(weights))
 with torch.no_grad():
  for i,l in enumerate(g.gpt.h[-2:]):
   def matrix(group):
    k=str(i)+group
    return v[k+'a']@v[k+'b']
   q,o,val=map(matrix,['q','o','v'])
   cat=torch.cat([q,torch.zeros_like(q),val],dim=1)
   l.attn.c_attn.weight.add_(cat,alpha=scale)
   l.attn.c_proj.weight.add_(o,alpha=scale)
 assert g.inference_model.transformer is g.gpt
