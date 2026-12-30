"""Breeze TTS 2 presets and client for Jingjing voice (lazy / teasing sister style).

Author: 萌音nya (Bilibili: https://space.bilibili.com/548945918)
Repo:   https://github.com/mynya/jingjing-voice
Thanks: Bilibili @ms2308 (cloud compute)

Supports:
1. OpenAI-compatible `/v1/audio/speech` multipart endpoint (local Breeze server)
2. Printing ready-to-run `breeze-cli` (Breeze-TTS-2.cpp) commands with `--print-cmd`
"""

import argparse
import os
from pathlib import Path
import shlex
import subprocess
import wave
import urllib.request
import urllib.error
import uuid

ROOT = Path(__file__).resolve().parent
REFS_DIR = ROOT / 'refs'

REFS = {
    'xie': (
        'ref_jing_xie_10s.wav',
        '现在真来了，你又不乐意了？现在的观众就爱看这个！我又不是故意偷看的。好想你能天天陪着我。',
    ),
    'daily': (
        'ref_jing_10s.wav',
        '好想你能天天陪着我。现在真来了，你又不乐意了？我又不是故意偷看的。怎么能想这么危险的事呢？',
    ),
}

STYLES = {
    'natural': ('clone', 1.0, ''),
    'tease': (
        'direction',
        2.0,
        '慵懒漫不经心的大姐姐语气，带着点坏笑、调侃和很屑的得意感，尾音自然微微上挑，不赶不急。',
    ),
    'happy': (
        'direction',
        2.0,
        '前半句特别开心惊喜、带笑意，后半句转成亲昵俏皮的撒娇，语速自然不赶，像和熟悉的人聊天。',
    ),
    'shy': (
        'direction',
        2.0,
        '原本想保持慵懒傲娇、带点屑感的嘴硬，中间稍微有点害羞卡顿，最后又软下来轻轻撒娇，保留原音色。',
    ),
    'cling': (
        'direction',
        2.0,
        '有点舍不得对方走，慵懒亲昵地轻轻撒娇，语气柔软，尾音自然放松。',
    ),
    'sad': (
        'direction',
        2.0,
        '先轻声松口气，接着带着委屈、犹豫和轻微哽咽的哭腔，停顿自然有呼吸感，尾音柔软。',
    ),
}


def build_multipart(fields, file_field, file_path):
    boundary = '----JingjingBreeze' + uuid.uuid4().hex
    parts = []
    for k, v in fields.items():
        if v is None or v == '':
            continue
        parts.append(
            f'--{boundary}\r\n'
            f'Content-Disposition: form-data; name="{k}"\r\n\r\n'
            f'{v}\r\n'.encode('utf-8')
        )
    data = Path(file_path).read_bytes()
    parts.append(
        f'--{boundary}\r\n'
        f'Content-Disposition: form-data; name="{file_field}"; filename="{Path(file_path).name}"\r\n'
        f'Content-Type: audio/wav\r\n\r\n'.encode('utf-8')
        + data
        + b'\r\n'
    )
    parts.append(f'--{boundary}--\r\n'.encode('utf-8'))
    return boundary, b''.join(parts)


def cli_args(model_gguf, text, ref_path, ref_text, instruction, cfg_scale, seed, out_path):
    parts = [
        'breeze-cli',
        str(model_gguf),
        '--text', text,
        '--ref-audio', str(ref_path),
        '--ref-text', ref_text,
        '--cfg-scale', str(cfg_scale),
        '--seed', str(seed),
        '--output', str(out_path),
    ]
    if instruction:
        parts.extend(['--instruction', instruction])
    return parts


def format_cli_cmd(*args):
    return shlex.join(cli_args(*args))


def synth(
    text,
    out,
    style='tease',
    ref='xie',
    instruction=None,
    cfg_scale=None,
    seed=42,
    api='http://127.0.0.1:8772/v1/audio/speech',
    api_key='',
    print_cmd=False,
    model_gguf='breeze-tts-2-q8_0.gguf',
    cli=None,
    te_cpu=False,
):
    if ref not in REFS:
        raise ValueError(f'未知参考母带: {ref}，可选 {list(REFS)}')
    if style not in STYLES:
        raise ValueError(f'未知语气: {style}，可选 {list(STYLES)}')

    ref_file, ref_text = REFS[ref]
    ref_path = REFS_DIR / ref_file
    mode, default_cfg, default_inst = STYLES[style]
    use_cfg = default_cfg if cfg_scale is None else cfg_scale
    use_inst = default_inst if instruction is None else instruction
    if use_inst:
        mode = 'direction'

    if cli:
        if not Path(model_gguf).is_file():
            raise SystemExit('未找到 GGUF，请先运行 setup_breeze.py --download 或指定 --model')
        args = cli_args(model_gguf, text, ref_path, ref_text, use_inst, use_cfg, seed, out)
        args[0] = str(cli)
        if te_cpu:
            args.append("--te-cpu")
        subprocess.run(args, check=True)
        with wave.open(str(out), 'rb') as audio:
            if not audio.getnframes():
                raise RuntimeError('生成了空音频')
        return
    if print_cmd:
        cmd = format_cli_cmd(model_gguf, text, ref_path, ref_text, use_inst, use_cfg, seed, out)
        print(cmd)
        return

    fields = {
        'text': text,
        'ref_text': ref_text,
        'mode': mode,
        'cfg_scale': str(use_cfg),
        'seed': str(seed),
        'response_format': 'wav',
    }
    if use_inst:
        fields['instruction'] = use_inst

    boundary, body = build_multipart(fields, 'ref_audio', ref_path)
    headers = {'Content-Type': f'multipart/form-data; boundary={boundary}'}
    token = api_key or os.environ.get('BREEZE_API_KEY', '')
    if token:
        headers['Authorization'] = f'Bearer {token}'

    req = urllib.request.Request(api, data=body, headers=headers, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            audio = resp.read()
    except urllib.error.URLError as exc:
        raise SystemExit(f'Breeze 请求失败: {exc.reason}。请检查本地服务和端口，或使用 --cli 运行 GGUF。') from exc
    if len(audio) < 44:
        raise RuntimeError('返回的音频数据异常或为空')
    Path(out).write_bytes(audio)
    print(f'saved {out} ({len(audio)} bytes, ref={ref}, style={style}, cfg={use_cfg}, seed={seed})')


def main():
    p = argparse.ArgumentParser(description='Breeze TTS 2 鲸鱼娘慵懒屑感预设推理客户端')
    p.add_argument('text', help='待合成中文正文（支持 [笑] [叹气] 等内联事件）')
    p.add_argument('--out', type=Path, default=Path('breeze.wav'))
    p.add_argument('--ref', choices=list(REFS), default='xie', help='参考母带：xie(默认慵懒屑感10s) / daily(日常慵懒10s)')
    p.add_argument('--style', choices=list(STYLES), default='tease', help='内置语气预设')
    p.add_argument('--instruction', default=None, help='自定义语气指令（覆盖预设）')
    p.add_argument('--cfg', type=float, default=None, help='覆盖 cfg_scale（默认 natural=1, 其余=2）')
    p.add_argument('--seed', type=int, default=42)
    p.add_argument('--api', default='http://127.0.0.1:8772/v1/audio/speech', help='OpenAI 兼容语音接口地址')
    p.add_argument('--api-key', default='', help='接口 Bearer Token（也可用环境变量 BREEZE_API_KEY）')
    p.add_argument('--print-cmd', action='store_true', help='不发请求，仅打印 Breeze-TTS-2.cpp (breeze-cli) 命令')
    p.add_argument('--model', default='breeze-tts-2-q8_0.gguf', help='--print-cmd 时使用的 GGUF 路径')
    a = p.parse_args()
    if not a.text.strip() or (not a.print_cmd and (a.out.suffix.lower() != '.wav' or a.out.exists())):
        p.error('请提供正文和一个尚不存在的 WAV 输出路径')
    synth(
        text=a.text,
        out=a.out,
        style=a.style,
        ref=a.ref,
        instruction=a.instruction,
        cfg_scale=a.cfg,
        seed=a.seed,
        api=a.api,
        api_key=a.api_key,
        print_cmd=a.print_cmd,
        model_gguf=a.model,
    )


if __name__ == '__main__':
    main()
