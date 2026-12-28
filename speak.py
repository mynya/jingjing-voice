import argparse
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
p = argparse.ArgumentParser()
p.add_argument('engine', choices=['qwen', 'index'])
p.add_argument('text')
p.add_argument('--model', type=Path, required=True)
p.add_argument('--out', type=Path, default=Path('result.wav'))
p.add_argument('--source', type=Path)
p.add_argument('--mode', choices=['clear','c','scene'], default='clear')
p.add_argument('--style', default='auto')
p.add_argument('--context', default='')
p.add_argument('--dtype', choices=['float16','bfloat16','float32'], default='float16')
p.add_argument('--adapter', choices=['r4','r8'])
p.add_argument('--scale', type=float)
a = p.parse_args()
if not a.text.strip() or a.out.suffix.lower() != '.wav' or a.out.exists():
    p.error('请提供正文和一个尚不存在的 WAV 输出路径')
if a.engine == 'qwen':
    import voice, render, mood
    if a.adapter or a.scale is not None:
        p.error('adapter 仅适用于 IndexTTS2')
    if a.style in voice.refs:
        voice.synth(voice.load(a.model, a.dtype), a.style, a.text, a.out)
    else:
        style = mood.choose(a.text,a.context,a.style,a.mode)
        print(a.mode, style)
        render.read(voice.load(a.model, a.dtype),a.text,a.mode,style,a.out)
else:
    if a.dtype != 'float16':
        p.error('dtype 仅适用于 Qwen3-TTS')
    import os
    os.environ['HF_HUB_OFFLINE']='1'
    if a.source:
        sys.path.insert(0,str(a.source.resolve()))
    import torch
    import numpy as np
    from indextts.infer_v2 import IndexTTS2, TextNormalizer
    from attention import apply_attention
    torch.set_num_threads(5)
    refs = ROOT/'refs'
    options = {
        'auto':{}, 'natural':{},
        'happy':dict(emo_vector=[.25,0.,0.,0.,0.,0.,.05,0.]),
        'sad':dict(emo_vector=[0.,0.,.25,0.,0.,.12,0.,.10]),
        'shy':dict(emo_audio_prompt=str(refs/'shy.wav'),emo_alpha=.8),
        'cheer':dict(emo_audio_prompt=str(refs/'cheer.wav'),emo_alpha=.65)
    }
    if a.style not in options:
        p.error(str(list(options)))
    # Simplified Chinese audition only. Spell out numbers before input.
    TextNormalizer.load=lambda self:None
    TextNormalizer.normalize=lambda self,t:''.join(self.zh_char_rep_map.get(c,c) for c in t)
    d=a.model.resolve()
    aux=dict(w2v_bert=str(d/'bert'),semantic_codec=str(d/'semantic_codec/model.safetensors'),
             campplus=str(d/'campplus_cn_common.bin'),bigvgan=str(d/'gan'))
    m=IndexTTS2(cfg_path=str(d/'config.yaml'),model_dir=str(d),device='cpu',
                use_qwen_emo=False,aux_paths=aux)
    if a.adapter:
        scale=a.scale if a.scale is not None else (.8 if a.adapter=='r4' else 1.)
        apply_attention(m.gpt,ROOT/'weights'/('index-'+a.adapter+'.safetensors'),scale)
    seed=19 if a.style=='sad' else 77
    random.seed(seed)
    torch.manual_seed(seed)
    np.random.seed(seed)
    with torch.inference_mode():
        m.infer(spk_audio_prompt=str(refs/'speaker.wav'),text=a.text,output_path=str(a.out),
                max_mel_tokens=max(220,18*len(a.text)+30),num_beams=2,**options[a.style])
