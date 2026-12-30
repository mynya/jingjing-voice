"""Local-only hardware probe and opt-in Breeze model installer. Python 3.10+."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request
import time

ROOT = Path(__file__).resolve().parent
PART_BYTES = 96 << 20
GGUF = 'HoppouAI/Breeze-TTS-2.cpp'
ORIGINAL = 'BreezeBlue/Breeze-TTS-2'
REVS = {GGUF: 'e4fae6493ffb8bbeacc402d1b36f18dfa18fc8d5',
        ORIGINAL: '3e28c5151381a722f1d8661b4118c298caa77aa4'}
FILES = {
    'q4': {'breeze-tts-2-q4_k.gguf': (2538909376, '483418fbbb438f5f1c08dbe2b017e42db0f1d126765cd3f772d8622a30a4915c')},
    'q8': {'breeze-tts-2-q8_0.gguf': (3568844480, 'a02bcc4b69b0601032727f8040c4942149b1b73aa0f69022fe5aaa6a8f0ef879')},
    'bf16': {
        'audio_tokenizer/model.safetensors': (682293092, '836b7b357f5ea43e889936a3709af68dfe3751881acefe4ecf0dbd30ba571258'),
        'model-00001-of-00002.safetensors': (4961989890, 'abf813781256e10cbe81f2dbb415f897556225d4dfa0282d67aa8ea164e114a9'),
        'model-00002-of-00002.safetensors': (2004567152, '36aa73b1a11361e1774db90d9c63c63303b294c022de112aa51904d940edcef1')
    }
}


def detect():
    cards = []
    try:
        result = subprocess.check_output([
            'nvidia-smi', '--query-gpu=name,memory.total,compute_cap',
            '--format=csv,noheader,nounits'], text=True, timeout=6, stderr=subprocess.DEVNULL)
        for row in result.splitlines():
            name, mb, cap = row.rsplit(',', 2)
            cards.append((name, int(mb), float(cap) >= 8))
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    if os.name == 'nt':
        import winreg
        key = r'SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}'
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key) as root:
                for i in range(winreg.QueryInfoKey(root)[0]):
                    try:
                        with winreg.OpenKey(root, winreg.EnumKey(root, i)) as card:
                            name = winreg.QueryValueEx(card, 'DriverDesc')[0]
                            size = winreg.QueryValueEx(card, 'HardwareInformation.qwMemorySize')[0]
                            if isinstance(size, int) and 0 < size < 2**40 and 'virtual' not in name.lower():
                                cards.append((name, size // 2**20, False))
                    except OSError:
                        continue
        except OSError:
            pass
    elif sys.platform.startswith('linux'):
        for p in Path('/sys/class/drm').glob('card[0-9]*/device/mem_info_vram_total'):
            try:
                cards.append((p.parents[1].name, int(p.read_text()) // 2**20, False))
            except (OSError, ValueError):
                continue
    return cards


def choose(cards):
    # Drivers can reserve a small slice of advertised VRAM. Never sum multiple GPUs.
    if any(capable and mb >= 12000 for _, mb, capable in cards):
        return 'bf16'
    return 'q8' if any(mb >= 7900 for _, mb, _ in cards) else 'q4'


def verify(path, spec):
    size, digest = spec
    if path.stat().st_size != size:
        raise ValueError(f'大小不符: {path}')
    h = hashlib.sha256()
    with path.open('rb') as src:
        for chunk in iter(lambda: src.read(4*1024*1024), b''):
            h.update(chunk)
    if h.hexdigest() != digest:
        raise ValueError(f'SHA-256 不符: {path}')


def from_release(dest):
    """Resume at a part boundary and verify before installing."""
    step = PART_BYTES
    size, _ = FILES['q4'][dest.name]
    tmp = dest.with_suffix('.gguf.download')
    url = 'https://github.com/mynya/jingjing-voice/releases/download/jing-q4-v1/'
    with tmp.open('r+b' if tmp.exists() else 'xb') as out:
        start = min(tmp.stat().st_size, size) // step
        for i in range(start, 26):
            name = f'{dest.name}.part{i:02d}'
            print(f'{i+1}/26  {name}', flush=True)
            for attempt in range(3):
                out.seek(i*step)
                try:
                    with urllib.request.urlopen(url + name, timeout=180) as response:
                        remaining = min(step, size - i*step)
                        while remaining:
                            block = response.read(min(remaining, 1024**2))
                            if not block:
                                raise OSError('分卷下载不完整')
                            out.write(block)
                            remaining -= len(block)
                        if response.read(1):
                            raise OSError('分卷长度异常')
                    break
                except OSError:
                    if attempt == 2:
                        raise
                    time.sleep(2)
    verify(tmp, FILES['q4'][dest.name])
    tmp.replace(dest)


def main():
    p = argparse.ArgumentParser(description='默认仅检测，不联网。下载即适用 licenses/Breeze-LICENSE.txt。')
    p.add_argument('--variant', choices=['auto', *FILES], default='auto')
    p.add_argument('--dir', type=Path, default=ROOT/'models'/'breeze')
    action = p.add_mutually_exclusive_group()
    action.add_argument('--download', action='store_true')
    action.add_argument('--github', action='store_true', help='从 GitHub Release 下载 Q4 并自动合并')
    action.add_argument('--merge', type=Path, help='合并已下载的 Q4 分卷')
    a = p.parse_args()
    cards = detect()
    parts = a.merge or a.github
    if parts and a.variant not in ('auto', 'q4'):
        p.error('仅支持 Q4 分卷')
    tier = 'q4' if parts else choose(cards) if a.variant == 'auto' else a.variant
    folder = a.dir.resolve()/tier
    repo = ORIGINAL if tier == 'bf16' else GGUF
    files = FILES[tier]
    dest = folder if tier == 'bf16' else folder/next(iter(files))
    required = sum(size for size, _ in files.values())
    print(json.dumps(dict(engine='breeze', variant=tier, gpu_mib=cards, weight_bytes=required,
                          model=str(dest), repo=repo, revision=REVS[repo]), ensure_ascii=False))
    if not (a.download or parts):
        return
    folder.mkdir(parents=True, exist_ok=True)
    for name, spec in files.items():
        if (folder/name).exists():
            verify(folder/name, spec)
            required -= spec[0]
    partial = dest.with_suffix('.gguf.download')
    if required and a.github and partial.is_file():
        required -= min(required, partial.stat().st_size) // PART_BYTES * PART_BYTES
    if shutil.disk_usage(folder).free < required + (256 << 20):
        raise SystemExit('空间不足。请用 --dir 指定其他磁盘。')
    if a.github and not dest.exists():
        from_release(dest)
    elif a.merge and not dest.exists():
        tmp = dest.with_suffix('.gguf.partial')
        with tmp.open('wb') as out:
            for i in range(26):
                with (a.merge/f'{dest.name}.part{i:02d}').open('rb') as src:
                    shutil.copyfileobj(src, out, 4 << 20)
        verify(tmp, files[dest.name])
        tmp.replace(dest)
    elif a.download and (required or tier == 'bf16'):
        try:
            from huggingface_hub import snapshot_download
        except ImportError:
            raise SystemExit('请先执行 python -m pip install -U huggingface_hub')
        snapshot_download(repo_id=repo, revision=REVS[repo], local_dir=str(folder),
                          allow_patterns=['*.json','*.safetensors','LICENSE'] if tier == 'bf16' else list(files))
    for name, spec in files.items():
        verify(folder/name, spec)
    print('已通过 SHA-256 校验', dest)


if __name__ == '__main__':
    main()
