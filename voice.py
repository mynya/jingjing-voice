from pathlib import Path
import os,time,json,sys
os.environ.update(HF_HUB_OFFLINE="1",TOKENIZERS_PARALLELISM="false")
import numpy as np,soundfile as sf,torch
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(5)
torch.set_num_interop_threads(1)
jing=Path(__file__).resolve().parent/'refs'
refs={'撒娇':('05_408','来来来，让我抱一抱！'),'温柔':('07_434','昨天晚上干什么了，把自己搞得那么累？'),'吃醋':('05_690','出去跟谁鬼混了？'),'轻声':('12_1247','好像都挺喜欢被爱着的感觉吧。')}
refs['清晰']=('B01_669','好想你能天天陪着我。')
def load(model):
 t=time.time()
 m=Qwen3TTSModel.from_pretrained(str(model),device_map='cpu',dtype=torch.float16,attn_implementation='sdpa')
 m.model.speech_tokenizer.model.float()
 print('loaded',time.time()-t,flush=True)
 return m
def synth(m,style,text,out,seed=42):
 key,prompt=refs[style]
 ref,sr=sf.read(jing/(key+'.wav'),dtype='float32')
 torch.manual_seed(seed)
 t=time.time()
 wavs,rate=m.generate_voice_clone(text=text,language='Chinese',ref_audio=(ref,sr),ref_text=prompt,non_streaming_mode=True,max_new_tokens=min(600,24+len(text)*6),temperature=.8,top_p=.95)
 y=np.asarray(wavs[0]).flatten()
 assert np.isfinite(y).all() and y.std()>.001
 print(style,len(y)/rate,'seconds generated in',time.time()-t,flush=True)
 y=y*min(.93/max(abs(y)),.085/y.std())
 sf.write(out,y,rate)
