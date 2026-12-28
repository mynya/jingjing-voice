# Author: 萌音nya (Bilibili: https://space.bilibili.com/548945918)
# Repo:   https://github.com/mynya/jingjing-voice (非商业转载须附作者与仓库地址)
import os,sys
from pathlib import Path
import voice as q
import numpy as np, soundfile as sf, torch
SCENES={
 'bright':'他终于回来了！用特别开心、惊喜的语气说，笑意明显，语速轻快，声音明亮上扬。',
 'sleep':'深夜，两个人已经快睡着了。用很困很困的气声轻轻地说，语速缓慢，声音低柔，尾音拖长。',
 'comfort':'对方刚受了委屈，温柔地低声安慰，稍慢一点，轻声收尾。',
 'cling':'有点舍不得对方走，轻轻撒娇，语气亲昵柔软。',
 'tease':'故意逗对方，忍着笑反问，语气俏皮，重音突出，尾音轻轻上挑。'
}
def read(m,text,mode,style,out):
 scene=mode=='scene'
 opts={}
 if scene:
  from clarity import clarify
  if style in SCENES:
   opts['instruct_ids']=m._tokenize_texts([m._build_instruct_text(SCENES[style])])

 base='清晰' if scene or mode=='clear' else '温柔'
 if scene:
  ref,line,seed='B01_772','现在真来了，你又不乐意了？',77
 elif style=='natural':return q.synth(m,base,text,out)
 elif mode=='clear' and style in ('comfort','sleep','cling'):
  ref,line,seed='B01_772','现在真来了，你又不乐意了？',77
  if style=='comfort':text=text.replace('，','…',1);seed=77
  if len(text)>1 and text.endswith('。'):text=text[:-1]
  if text and text[-1] not in '？！?!….,，~～':
   text+={'comfort':'。','sleep':'…','cling':'～'}[style]
  if style=='sleep':text=text.replace('，','……',1)
  if style=='cling':seed=67
 else:
  ref,line,seed={
   'bright':('A02_625','现在的观众就爱看这个！',67),
   'comfort':('A03_1138','怎么能想这么危险的事呢？',42),
   'cling':('B01_669','好想你能天天陪着我。',83),
   'tease':('B01_772','现在真来了，你又不乐意了？',77),
   'sleep':('B03_840','我又不是故意偷看的。',24)}[style]
 path=q.jing/(ref+'.wav')
 key,_=q.refs[base]
 def audio(p):return sf.read(p,dtype='float32')
 torch.manual_seed(seed)
 prompt=m.create_voice_clone_prompt(ref_audio=audio(path),ref_text=line)
 identity=m.create_voice_clone_prompt(ref_audio=audio(q.jing/(key+'.wav')),x_vector_only_mode=True)
 prompt[0].ref_spk_embedding=identity[0].ref_spk_embedding
 if text[-1] not in '。？！?!….,，~～':text+=dict(bright='！',sleep='…',tease='～',cling='～').get(style,'。')
 wave,sr=m.generate_voice_clone(text=text,language='Chinese',voice_clone_prompt=prompt,non_streaming_mode=True,max_new_tokens=min(600,28+len(text)*7),temperature=.8,top_p=.95,**opts)
 y=wave[0].flatten()
 if not np.isfinite(y).all() or y.std()<.001:raise ValueError('silent')
 # Keep the generated waveform at its native tempo to avoid phase artifacts.
 if scene:y=clarify(y,sr)
 elif style in ('sleep','comfort'):y[-int(sr*.26):]*=np.linspace(1,.80,len(y[-int(sr*.26):]))
 y*=min(.93/max(abs(y)),.085/y.std())
 sf.write(out,y,sr)
