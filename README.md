# 二创大肥鱼哦鲸鲸鲸鱼娘（deepseek娘）声音模型

**作者：B站 [@萌音nya](https://space.bilibili.com/548945918)** ｜ **原仓库：** https://github.com/mynya/jingjing-voice ｜ **交流 QQ 群：** `1142019937`

**转载说明：** 本项目允许非商业性质的转载、搬运与分享，但**必须清晰附上原作者（B站 `@萌音nya`，https://space.bilibili.com/548945918）以及原 GitHub 仓库地址（https://github.com/mynya/jingjing-voice）**。

这是一个中文合成语音二创项目，与 DeepSeek 官方无关。目标是让鲸鱼娘保留明亮、甜、略带慵懒和一点“屑感”的姐姐音，开心、害羞、撒娇和带哭腔的时候也听得出是同一个角色。

**特别致谢：** 感谢 B站 **@ms2308** 提供云端算力支持，帮助完成 Breeze TTS 2 的多轮长句音色与情绪调优。

**欢迎帮忙调声音。** 最想解决的问题是情绪一加强音色就变，长句容易赶，轻声时咬字发糊。可以只改一个参数，或在 Issues 留下一处听得出的差异。提交改进时请附同一句话的前后对比，见 [试听与贡献指南](CONTRIBUTING.md)。

## 推荐先试这三版

| 推荐 | 适合听什么 | 局限 |
| --- | --- | --- |
| **Breeze TTS 2 · 慵懒屑感 10s 母带（新）** | 长句活人感、自然呼吸停顿、慵懒与俏皮“屑感”，情绪转折自然 | 上游底模 3B（约 7.7 GB，建议 12 GB+ N 卡或 GGUF/云算力），权重仅限非商用 |
| 千问清晰版 Qwen3-TTS · clear | 日常聊天、咬字和音色稳定性。用 B01_669 做自然语气参考 | 情感变化有时很轻 |
| IndexTTS 2 原版 · 无适配器 | 同一句话的开心、害羞和难过对照 | 强情绪可能变声，难过不一定像哭腔 |

三版都用参考音复现，默认不加载微调权重。仓库提供短参考音、10 秒多句拼接参考母带、推理代码、增量权重和旧版音色参数。基础模型请从各自上游下载。以下命令从本仓库根目录运行，分开使用各自环境。输出文件已存在时请换文件名。

## Breeze TTS 2（慵懒屑感长句版）

基于上游 [BreezeBlue/Breeze-TTS-2](https://huggingface.co/BreezeBlue/Breeze-TTS-2)（推理源码 [breezeblue-ai/breeze-tts](https://github.com/breezeblue-ai/breeze-tts)）。按本机配置可选择以下跑法：

1. **有 12 GB+ N 卡**：直接跑官方原版 Breeze TTS 2（下载约 **7.7 GB**，满血 BF16 效果）。
2. **只有 8 GB N 卡、AMD 显卡或普通电脑**：使用社区 [Breeze-TTS-2.cpp](https://github.com/HoppouAI/Breeze-TTS-2.cpp/releases) + `breeze-tts-2-q8_0.gguf` 量化版（下载仅约 **3.3 GB**，支持 Vulkan / CUDA 加速，显存占用约 4.3–5 GB，也支持 CPU 回退）。
3. **不想折腾 Breeze 或配置更低**：可直接使用本仓库完整保留的**千问清晰版（Qwen3-TTS）**或 **IndexTTS 2 原版**。

实测要点：
- **用 10 秒多句参考母带锁住音色**：单条 2 秒参考音在强情绪下容易变声，仓库新增两套由已有 44.1 kHz 公开片段等响度拼接的 10 秒参考母带：
  - `refs/ref_jing_xie_10s.wav`（10.20s，**默认**，强化慵懒 + 俏皮屑感，由 `B01_772 + A02_625 + B03_840 + B01_669` 拼接）
  - `refs/ref_jing_10s.wav`（10.46s，偏向甜美慵懒日常，由 `B01_669 + B01_772 + B03_840 + A03_1138` 拼接）
- **情绪导演建议 `cfg_scale=2`**：实测 `cfg=4` 容易把音色拉偏，`cfg=2` 可在保留情绪张力的同时稳住鲸鱼娘原本声线；纯克隆日常模式用 `cfg=1`。正文支持 `[笑]`、`[叹气]` 等中文内联发声事件。
- **仓库附带两条长句试听样音**：
  - [samples/Breeze-xie-tease.wav](samples/Breeze-xie-tease.wav)（慵懒屑感调侃长句，`ref_jing_xie_10s` + `cfg=2`）
  - [samples/Breeze-long-daily.wav](samples/Breeze-long-daily.wav)（日常慵懒长句，`ref_jing_10s` + `clone` + `cfg=1`）

~~~sh
# 1) 对接本地 OpenAI 兼容 Breeze 语音服务（默认 http://127.0.0.1:8772/v1/audio/speech）
python speak.py breeze "[笑] 哟，这不是某位大忙人嘛，怎么，终于想起我来啦？" --style tease --out tease.wav
python speak.py breeze "哎呀，你可算忙完啦？先歇一会儿，慢慢听你说。" --ref daily --style natural --out daily.wav

# 2) 使用 Breeze-TTS-2.cpp (breeze-cli) 时直接打印完整复现命令
python speak.py breeze "[笑] 哟，这不是某位大忙人嘛？" --style tease --print-cmd --model breeze-tts-2-q8_0.gguf
~~~

内置 `--style`：`tease`（默认，慵懒屑感调侃）、`natural`（日常慵懒克隆）、`happy`（开心撒娇）、`shy`（嘴硬害羞带屑感）、`cling`（慵懒撒娇）、`sad`（委屈重逢带哭腔）。自定义指令或接口地址见 `breeze.py`。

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

## 交流与赞助支持

- **交流 QQ 群**：`1142019937`（欢迎加入反馈问题、分享试听或一起参与项目调优！）
- 如果觉得这个项目对你有帮助，欢迎给仓库点个 **Star ★**；有条件的小伙伴也可以自愿打赏请作者喝杯奶茶（赞助仅代表对作者整理与调优工作的个人鼓励，不构成任何上游模型或素材的商业授权）：

| 支付宝 | 微信赞赏 |
| :---: | :---: |
| <img src="assets/donate-alipay.png" alt="支付宝收款码" width="240" /> | <img src="assets/donate-wechat.jpg" alt="微信赞赏码" width="240" /> |

## 来源与使用范围

参考音取自项目使用的鲸鱼娘二创素材的短人声片段，部分文件是同一段人声的不同处理版本。仅包含推理用片段。请勿上传整段视频、未获授权的素材、私人聊天或凭据。请标明合成语音，勿用于冒充、诈骗或误导。公开可下载不代表取得第三方素材的商业授权。权利人可通过 Issue 指明文件名请求更正或移除。

使用或分发 IndexTTS 2 相关衍生内容须遵守随附的 [英文协议](licenses/IndexTTS-LICENSE) 和 [中文协议](licenses/IndexTTS-LICENSE_ZH.txt)，下游分发时须保留协议及版权声明。使用 Breeze TTS 2 上游权重及自托管输出须遵守 [BreezeBlue Research and Non-Commercial License](https://huggingface.co/BreezeBlue/Breeze-TTS-2/blob/main/LICENSE)（仅限研究与非商业用途）。其他上游模型分别受原协议约束。

Any modifications made to the original model in this Derivative Work are not endorsed, warranted, or guaranteed by the original right-holder of the original model, and the original right-holder disclaims all liability related to this Derivative Work.
