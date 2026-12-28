# Author: 萌音nya (Bilibili: https://space.bilibili.com/548945918)
# Repo:   https://github.com/mynya/jingjing-voice (非商业转载须附作者与仓库地址)
from pathlib import Path
from huggingface_hub import hf_hub_download
repos=[('IndexTeam/IndexTTS-2','', 'gpt.pth s2mel.pth bpe.model config.yaml feat1.pt feat2.pt wav2vec2bert_stats.pt LICENSE_ZH.txt'),('facebook/w2v-bert-2.0','bert','model.safetensors config.json preprocessor_config.json'),('amphion/MaskGCT','','semantic_codec/model.safetensors'),('funasr/campplus','','campplus_cn_common.bin'),('nvidia/bigvgan_v2_22khz_80band_256x','gan','config.json bigvgan_generator.pt')]
for repo,folder,files in repos:
    for name in files.split():
        hf_hub_download(repo, name, local_dir=str(Path('models/index')/folder))
