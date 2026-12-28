# Author: 萌音nya (Bilibili: https://space.bilibili.com/548945918)
# Repo:   https://github.com/mynya/jingjing-voice (非商业转载须附作者与仓库地址)
"""Gentle sentence-level equalization for the 24 kHz Qwen decoder."""
import numpy as np
from scipy.signal import lfilter,welch

def clarify(y,sr):
    if sr!=24000 or len(y)<1024:return y
    f,p=welch(y,sr,nperseg=1024)
    def power(lo,hi):
        return p[(f>=lo)&(f<hi)].sum()+1e-16
    rel=10*np.log10(power(2200,4000)/power(300,2200))
    gain=np.clip((-23.5-rel)*.82,0,4.5)
    if gain==0:return y
    def bell(x,hz,q,db):
        w=2*np.pi*hz/sr
        a=10**(db/40)
        b=np.sin(w)/(2*q)
        c=-2*np.cos(w)
        return lfilter([1+b*a,c,1-b*a],[1+b/a,c,1-b/a],x)
    z=bell(y,855,1.35,-min(1.1,gain*.26))
    z=bell(z,3000,1.06,gain)
    return z*min(.93/max(abs(z)),y.std()/max(z.std(),1e-9))
