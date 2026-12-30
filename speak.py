# Author: 萌音nya (Bilibili: https://space.bilibili.com/548945918)
# Repo:   https://github.com/mynya/jingjing-voice (非商业转载须附作者与仓库地址)
import argparse
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
p = argparse.ArgumentParser()
p.add_argument('engine', nargs='?', default='breeze', choices=['qwen', 'index', 'breeze'])
p.add_argument('text')
p.add_argument('--model', type=Path)
p.add_argument('--out', type=Path, default=Path('result.wav'))
p.add_argument('--source', type=Path)
p.add_argument('--mode', choices=['clear','c','scene'], default='clear')
p.add_argument('--style', default='auto')
p.add_argument('--context', default='')
p.add_argument('--dtype', choices=['float16','bfloat16','float32'], default='float16')
p.add_argument('--adapter', choices=['r4','r8'])
p.add_argument('--scale', type=float)
p.add_argument('--ref', choices=['xie','daily'], default='xie')
p.add_argument('--cfg', type=float)
p.add_argument('--seed', type=int, default=42)
p.add_argument('--api', default='http://127.0.0.1:8772/v1/audio/speech')
p.add_argument('--api-key', default='')
p.add_argument('--print-cmd', action='store_true')
p.add_argument('--cli', help='直接运行本机 breeze-cli 可执行文件')
p.add_argument('--te-cpu', action='store_true', help='配合 --cli 使用，文本编码器放到 CPU')
a = p.parse_args()
if a.te_cpu and not a.cli:
    p.error('--te-cpu 需指定 --cli')
if a.cli and (a.engine != 'breeze' or a.print_cmd):
    p.error('--cli 仅用于 Breeze 本地推理，不能与 --print-cmd 同用')
if not a.text.strip() or (not a.print_cmd and (a.out.suffix.lower() != '.wav' or a.out.exists())):
    p.error('请提供正文和一个尚不存在的 WAV 输出路径')
if a.engine == 'breeze':
    import breeze
    style = 'tease' if a.style == 'auto' else a.style
    if (a.cli or a.print_cmd) and not a.model:
        from setup_breeze import choose, detect, FILES
        variant = choose(detect())
        if variant == 'bf16':
            variant = 'q8'
        for tier in (variant, 'q4', 'q8'):
            candidate = ROOT/'models'/'breeze'/tier/next(iter(FILES[tier]))
            if candidate.exists():
                a.model = candidate
                break
        if a.model is None:
            a.model = ROOT/'models'/'breeze'/variant/next(iter(FILES[variant]))
    breeze.synth(
        cli=a.cli,
        te_cpu=a.te_cpu,
        text=a.text,
        out=a.out,
        style=style,
        ref=a.ref,
        cfg_scale=a.cfg,
        seed=a.seed,
        api=a.api,
        api_key=a.api_key,
        print_cmd=a.print_cmd,
        model_gguf=str(a.model) if a.model else 'breeze-tts-2-q8_0.gguf',
    )
elif a.engine == 'qwen':
    if not a.model:
        p.error('qwen 需要提供 --model')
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
    if not a.model:
        p.error('index 需要提供 --model')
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
