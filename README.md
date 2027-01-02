# 二创大肥鱼哦鲸鲸鲸鱼娘（deepseek娘）声音模型

**作者：B站 [@萌音nya](https://space.bilibili.com/548945918)** ｜ **原仓库：** https://github.com/mynya/jingjing-voice ｜ **交流 QQ 群：** `1142019937`

**转载说明：** 本项目允许非商业性质的转载、搬运与分享，但**必须清晰附上原作者**（B站 [`@萌音nya`](https://space.bilibili.com/548945918)）**以及原 GitHub 仓库地址**（[https://github.com/mynya/jingjing-voice](https://github.com/mynya/jingjing-voice)）。

**作品署名：** 使用本项目的模型或其生成的语音制作并发布视频、音频等作品时，**必须在作品简介中注明本项目作者**。可直接复制以下署名：

> 鲸鱼娘声音模型项目作者：B站 @萌音nya

这是一个中文合成语音二创项目，与 DeepSeek 官方无关。目标是让鲸鱼娘保留明亮、甜、略带慵懒和一点“屑感”的姐姐音，开心、害羞、撒娇和带哭腔的时候也听得出是同一个角色。

**特别致谢：** 感谢 B站 **@ms2308** 提供云端算力支持，帮助完成 Breeze TTS 2 的多轮长句音色与情绪调优。

**欢迎帮忙调声音。** 最想解决的问题是情绪一加强音色就变，长句容易赶，轻声时咬字发糊。可以只改一个参数，或在 Issues 留下一处听得出的差异。提交改进时请附同一句话的前后对比，见 [试听与贡献指南](CONTRIBUTING.md)。

## 快速开始 · 默认使用 Breeze TTS 2

**Derived from Breeze TTS 2 by BreezeBlue and licensed for research and non-commercial use only.**

先听 [慵懒调侃](samples/Breeze-xie-tease.wav) 或 [日常长句](samples/Breeze-long-daily.wav)。模型和自托管生成内容仅限研究与非商业使用，详见 [许可](licenses/Breeze-LICENSE.txt) 和 [来源](NOTICE)。GGUF 由 HoppouAI 量化，本项目提供鲸鱼娘参考音、预设和下载工具。

**交给 AI 助手时**，可复制这句话给它：

> 请读 AGENTS.md，在我的电脑上运行 setup_breeze.py 检测配置，按推荐档下载并安装 Breeze，生成一条鲸鱼娘试听。如果现有模型可用，优先复用。

### 1. 选择模型

在仓库根目录用 Python 3.10+ 运行。第一条只检测，后两条用于在当前 Python 环境安装下载工具和下载推荐档。克隆仓库不会自动下载模型。

~~~sh
python setup_breeze.py
python -m pip install -U huggingface_hub
python setup_breeze.py --download
~~~

| 自动选择顺序 | 推荐环境 | 权重大小（十进制） | 手动选择 |
| --- | --- | --- | --- |
| 官方 BF16 | nvidia-smi 报告计算能力 ≥ 8.0 且单卡显存 ≥ 12000 MiB | [约 7.65 GB](https://huggingface.co/BreezeBlue/Breeze-TTS-2) | --variant bf16 |
| Q8_0 | 其余检测到单卡显存 ≥ 7900 MiB，如 RX 6600 XT 8GB | [约 3.57 GB](https://huggingface.co/HoppouAI/Breeze-TTS-2.cpp/resolve/e4fae6493ffb8bbeacc402d1b36f18dfa18fc8d5/breeze-tts-2-q8_0.gguf) | --variant q8 |
| Q4_K | 低显存、CPU 或未识别显卡 | [约 2.54 GB](https://huggingface.co/HoppouAI/Breeze-TTS-2.cpp/resolve/e4fae6493ffb8bbeacc402d1b36f18dfa18fc8d5/breeze-tts-2-q4_k.gguf) | --variant q4 |

这些是保守选档规则，文件体积小于运行时所需内存。检测使用 nvidia-smi、Windows 显卡注册表和 Linux DRM 显存信息，不叠加多卡容量。未验证驱动可用性、剩余显存或推理速度。共享显存、虚拟机、混合显卡可能判断不准。下载前可手动改档，例如：

~~~sh
python setup_breeze.py --variant q4 --download
~~~

权重默认放到 models/breeze/ 下对应的 q4、q8 或 bf16 子目录。可用 --dir 指定其他根目录。脚本固定上游版本并检查权重 SHA-256。检测到已有文件损坏会停止，请换目录或先备份异常文件。

**GitHub 镜像**：[Q4_K 低显存版](https://github.com/mynya/jingjing-voice/releases/tag/jing-q4-v1) 与上游 Q4_K 整包字节一致，下载时保留 NOTICE 和完整许可。访问 Hugging Face 不方便时，可用 Python 标准库下载 26 个分卷并自动合并。中途断开可重跑，按完整分卷续传。

~~~sh
python setup_breeze.py --github
~~~

若已手动下载全部 part00 至 part25 到同一目录，可运行 python setup_breeze.py --merge "./parts"。校验不通过时请检查文件，或用 --dir 另选空目录重试。不要单独加载分卷。

### 2. 让她开口

**Q4 和 Q8** 使用 [Breeze-TTS-2.cpp 运行时](https://github.com/HoppouAI/Breeze-TTS-2.cpp/releases/tag/v0.1.7)。Windows x64 或 Linux x64 可解压对应的 Vulkan 包，保留同目录动态库。把下例的可执行文件路径改成自己的实际位置。CPU 或其他平台请先按上游指引准备兼容运行时。

~~~sh
python speak.py "你说的是真的吗？" --cli "./bin/breeze-cli.exe" --out demo.wav
python speak.py "我等你好久啦。" --cli "./bin/breeze-cli.exe" --model models/breeze/q4/breeze-tts-2-q4_k.gguf --style shy --te-cpu --out shy.wav
~~~

第一条会在默认目录寻找已安装的 GGUF。第二条显式使用 Q4，--te-cpu 将文本编码器放到 CPU 以节省显存。Linux 下请使用实际的 breeze-cli 路径。文件名已存在时请更换输出名。

**官方 BF16** 使用 [上游 Python 环境](https://github.com/breezeblue-ai/breeze-tts)。安装好上游依赖后，在其推理源码目录运行下方第一条，把目录参数替换成上面检测结果的 model 绝对路径。保持服务运行，在另一个终端回到鲸鱼娘项目根目录执行第二条。

~~~sh
python -m breeze_infer.api "/path/to/models/breeze/bf16" --host 127.0.0.1 --port 8772
python speak.py "好呀，那我再陪你一会儿。" --ref daily --style natural --out daily.wav
~~~

只传正文默认选择 Breeze。未指定 --cli 时默认连接本机 8772 端口，未启动服务会提示连接失败。旧的 speak.py breeze、qwen、index 命令仍可使用。


## 三种语音引擎对比

| 推荐 | 适合听什么 | 局限 |
| --- | --- | --- |
| **Breeze TTS 2 · 慵懒屑感 10s 母带（新）** | 长句活人感、自然呼吸停顿、慵懒与俏皮“屑感”，情绪转折自然 | 上游底模 3B（约 7.7 GB，建议 12 GB+ N 卡或 GGUF/云算力），权重仅限非商用 |
| 千问清晰版 Qwen3-TTS · clear | 日常聊天、咬字和音色稳定性。用 B01_669 做自然语气参考 | 情感变化有时很轻 |
| IndexTTS 2 原版 · 无适配器 | 同一句话的开心、害羞和难过对照 | 强情绪可能变声，难过不一定像哭腔 |

三版都用参考音复现，默认不加载微调权重。仓库提供短参考音、10 秒多句拼接参考母带、推理代码、增量权重和旧版音色参数。基础模型请从各自上游下载。以下命令从本仓库根目录运行，分开使用各自环境。输出文件已存在时请换文件名。

## Breeze TTS 2 音色与情绪参数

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
