# Author: 萌音nya (Bilibili: https://space.bilibili.com/548945918)
# Repo:   https://github.com/mynya/jingjing-voice (非商业转载须附作者与仓库地址)
from pathlib import Path
import argparse

p = argparse.ArgumentParser()
p.add_argument('version',choices=['jing','jing-v2','jing-ab','kokoro-1','kokoro-2','kokoro-3'])
p.add_argument('base',type=Path)
p.add_argument('output',type=Path)
a=p.parse_args()
root=Path(__file__).resolve().parent/'weights'
if a.output.exists():
    p.error('目标文件已存在')
if a.version.startswith('kokoro'):
    import numpy as np
    bank=np.fromfile(a.base,dtype='<f4').reshape(54,510,256)
    bank[53]=np.load(root/(a.version+'.npy'),allow_pickle=False)
    bank.tofile(a.output)
else:
    import torch
    from safetensors.torch import load_file
    checkpoint=torch.load(a.base,map_location='cpu',weights_only=True)
    params=checkpoint['weight']
    for name,delta in load_file(str(root/(a.version+'.safetensors'))).items():
        key=name if name in params else 'model.'+name
        if key not in params or params[key].shape!=delta.shape:
            raise ValueError('底模不匹配 '+key)
        params[key]=(params[key].float()+delta.float()).to(params[key].dtype)
    torch.save(checkpoint,a.output)
