# 草稿 v1

| 项目 | 记录 |
| --- | --- |
| 题目 | 指定长度的零和子列与模平方提升 |
| 适用范围 | 孙智伟 arXiv:2606.18234v5 猜想 1.1(i) |
| 版本时间（UTC） | `2026-12-25T07:49:24Z` |
| 版本时间（北京时间） | `2026-12-25T15:49:24+08:00` |
| 仓库 | [huiminZheng-collab/sun-conjecture-1-1-i-proof-candidate](https://github.com/huiminZheng-collab/sun-conjecture-1-1-i-proof-candidate) |
| 状态 | AI 辅助研究草稿，未经过外部同行评审 |

时间取自准备本版源材料时的系统时钟。两行时间表示同一时刻，Git 提交时间另见提交记录。此处未申请第三方授时公证。`SHA256SUMS.txt` 列出本版中除清单自身之外的所有跟踪文件及其 SHA-256。

主稿与附记给出两条素数路线。主稿覆盖所有模数，附记依赖对 Lin 原论证的逐项修改。主稿独立于附记的带点逆定理。

复算使用 Python 3.12 标准库，运行 `python -B sun_verify.py`，不要使用 `-O`。输出见 `REPLAY.txt`。若需重建证书，先在仓库副本中运行下列命令，文件将被替换。不同平台生成的压缩字节可能不同，可对解压后的逐行数据另作比较。

~~~text
python -B sun_make_base.py
python -B sun_make_certificates.py
python -B sun_make_certificates.py --primes
~~~

PDF 由 XeLaTeX 编译。安装含 ctex 和 Fandol 字体的 TeX 发行版后运行两次 `xelatex -halt-on-error sun-1-1-i-draft-v1.tex`，以生成目录和页码。
