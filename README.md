# 二创大肥鱼哦鲸鲸鲸鱼娘（deepseek娘）声音模型

这是一个中文合成语音二创项目，与 DeepSeek 官方无关。目标是让鲸鱼娘保留明亮、甜、略带慵懒的姐姐音，开心、害羞和带哭腔的时候也听得出是同一个角色。

**欢迎帮忙调声音。** 最想解决的问题是情绪一加强音色就变，长句容易赶，轻声时咬字发糊。可以只改一个参数，或在 Issues 留下一处听得出的差异。提交改进时请附同一句话的前后对比，见 [试听与贡献指南](CONTRIBUTING.md)。

## 先试这两版

| 推荐 | 适合听什么 | 局限 |
| --- | --- | --- |
| 千问清晰版 Qwen3-TTS · clear | 日常聊天、咬字和音色稳定性。用 B01_669 做自然语气参考 | 情感变化有时很轻 |
| IndexTTS 2 原版 · 无适配器 | 同一句话的开心、害羞和难过对照 | 强情绪可能变声，难过不一定像哭腔 |

两版都用参考音复现，默认不加载微调权重。仓库提供短参考音、推理代码、增量权重和旧版音色参数。基础模型请从各自上游下载。以下命令从本仓库根目录运行，分开使用两个 Python 环境。输出文件已存在时请换文件名。

## 千问清晰版

参考 [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS)。本地使用 CPU、PyTorch 2.8.0、SDPA。请先安装 SoX 并加入 PATH。

~~~sh
python -m pip install torch==2.8.0 torchaudio==2.8.0 qwen-tts==0.1.1 transformers==4.57.3 scipy soundfile
hf download Qwen/Qwen3-TTS-12Hz-1.7B-Base --local-dir models/qwen
python speak.py qwen "你说的是真的吗？" --model models/qwen --style natural --out clear.wav
python speak.py qwen "那我再陪你一会儿。" --model models/qwen --mode c --style natural --out gentle.wav
~~~

- 默认 clear。温柔 C 用 c。实验版 scene 通过内部接口传入场景指令并做轻度均衡，效果受依赖版本影响。
- 默认 auto 按文字和可选的 --context 上文匹配规则。也可指定 --style natural、bright、comfort、cling、tease 或 sleep。固定旧参考音可直接指定中文名 清晰、温柔、撒娇、吃醋、轻声。
- 默认以 `float16` 在 CPU 加载，支持通过 `--dtype float16|bfloat16|float32` 切换加载精度。在纯 CPU、内存受限环境使用 `Qwen/Qwen3-TTS-12Hz-0.6B-Base` 时，若采样阶段出现 `RuntimeError: probability tensor contains either inf, nan or element < 0`，请改用 `--dtype bfloat16`（如 `python speak.py qwen "你说的是真的吗？" --model models/qwen-0.6b --style natural --dtype bfloat16 --out clear.wav`）。注意：`0.6B Base` 适合低内存流程验证，音色还原与情绪表现不代表推荐的 `1.7B Base`。
- 改语境规则看 mood.py，改参考音组合、标点和随机种子看 render.py 与 voice.py，改均衡看 clarity.py。这里没有千问微调权重。

## IndexTTS 2 原版与两组实验权重

请先阅读 [上游协议](licenses/IndexTTS-LICENSE_ZH.txt)。参照 [IndexTTS](https://github.com/index-tts/index-tts) 安装独立环境。使用支持 aux_paths 和 use_qwen_emo 的 infer_v2，本地测试环境为 transformers 4.52.1。以下使用 uv，在 Windows 和 Linux 下均可从项目根目录运行。

~~~sh
git clone https://github.com/index-tts/index-tts.git
uv sync --project index-tts
uv run --project index-tts python download_index.py
uv run --project index-tts python speak.py index "你说的是真的吗？" --model models/index --source index-tts --out index.wav
uv run --project index-tts python speak.py index "你说的是真的吗？" --model models/index --source index-tts --style shy --out shy.wav
~~~

下载脚本从 Hugging Face 获取 IndexTeam/IndexTTS-2 和四个辅助模型。若跨目录运行请使用绝对路径。该入口针对简体中文短句，数字请写成汉字。auto 与 natural 均为自然语气，可切换 happy、cheer、shy、sad。speaker.wav 固定音色，shy.wav 和 cheer.wav 控制情绪。

实验时在命令后加 --adapter r4 --scale 0.8 或 --adapter r8 --scale 1，并更换输出名。attention.py 仅在内存中修改 GPT 最后两层的 Q、V 和输出投影。r8 曾出现吞字，r4 有时语气不自然。比较时请保留不加适配器的结果。

## 旧版归档

- [GPT-SoVITS](https://github.com/RVC-Boss/GPT-SoVITS) 的 jing、jing-v2、jing-ab 都基于原始 GPT 权重，三者互斥。使用 PyTorch 2.8 和 safetensors。运行下方命令后，在上游界面选择生成的 GPT 文件和 s2Gv2ProPlus.pth，参考音可用 refs/07_434.wav，文本见 [对照表](refs/text.tsv)。
- Kokoro 多语言 v1.0 使用原始 54 声线 voices.bin。kokoro-1 为早期部署版，kokoro-2 和 kokoro-3 为实验参数。将生成的文件作为新音色库，选择编号 53。
- 更早试用过 [Femme-GPT-SoVITS](https://github.com/Remuimit/Femme-GPT-SoVITS)，第三方原模型和配套样本由原作者提供，未打包。

~~~sh
python legacy.py jing-ab s1bert25hz-5kh-longer-epoch=12-step=369668.ckpt jing-ab.ckpt
python legacy.py kokoro-1 voices.bin custom-voices.bin
~~~

## 来源与使用范围

参考音取自项目使用的鲸鱼娘二创素材的短人声片段，部分文件是同一段人声的不同处理版本。仅包含推理用片段。请勿上传整段视频、未获授权的素材、私人聊天或凭据。请标明合成语音，勿用于冒充、诈骗或误导。公开可下载不代表取得第三方素材的商业授权。权利人可通过 Issue 指明文件名请求更正或移除。

使用或分发 IndexTTS 2 相关衍生内容须遵守随附的 [英文协议](licenses/IndexTTS-LICENSE) 和 [中文协议](licenses/IndexTTS-LICENSE_ZH.txt)，下游分发时须保留协议及版权声明。其他上游模型分别受原协议约束。

Any modifications made to the original model in this Derivative Work are not endorsed, warranted, or guaranteed by the original right-holder of the original model, and the original right-holder disclaims all liability related to this Derivative Work.
