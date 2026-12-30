# 鲸鱼娘语音项目 · Agent 使用说明

本项目默认使用 Breeze TTS 2。用户明确指定模型、设备或已有安装时优先按用户要求。仅阅读仓库时不启动下载或推理。

1. 在仓库根目录运行 python setup_breeze.py。该命令离线检测并输出 JSON。先检查已有文件和用户配置，勿重复下载。GPU 数据只在本机处理。
2. 用户要求安装或运行时，说明预选档位、体积及研究和非商用许可。阅读 NOTICE 和 licenses/Breeze-LICENSE.txt。选择兼容的 Python 3.10+ 环境，缺少 huggingface_hub 时在独立环境安装。运行 python setup_breeze.py --download。默认只下载一个档位。无足够显存或驱动不兼容时可显式降档，说明原因，不要静默再下另一套。
3. Q4/Q8 走社区 breeze-cli，按 README 获取匹配系统的运行时。python speak.py "你说的是真的吗？" --cli 路径 --out demo.wav。优先传入 JSON 的 model 路径作为 --model，尤其是指定 --dir 或保留多套模型时。
4. BF16 使用上游 PyTorch 环境，从下载目录启动本机 API，见 README。未启动服务时别直接请求 8772。不要把参考音交给未授权的外部接口。
5. 验收时确认输出文件可解码、有声音，报告模型、路径和实测结果。保留原来的千问和 IndexTTS 2，未经用户要求不修改系统设置或上传文件。
