# Version history

## Draft 1.1 · English edition and corrected Chinese edition

The revision was prepared at **2026-12-25T10:26:00Z** (2026-12-25T18:26:00+08:00). This is a system-clock timestamp for the source revision. The Git commit has its own time. Neither is an independent timestamp attestation.

- [English manuscript](sun-1-1-i-v1.1-en.pdf) and [source](sun-1-1-i-v1.1-en.tex) are the primary reading edition. This is a reorganization of the proof with equations (1)–(16) retained. It omits historical detours and the redundant application of Grynkiewicz’s Theorem 3.3.
- [Corrected Chinese manuscript](sun-1-1-i-v1.1-zh.pdf), [source](sun-1-1-i-v1.1-zh.tex) and [Markdown](sun_composite_reduction.md) retain the longer discussion.
- [Original snapshot](https://github.com/huiminZheng-collab/sun-conjecture-1-1-i-proof-candidate/tree/725ecd1d51fef9c37c929567efe1880a6916767a) fixes the v1 files. The original [PDF](sun-1-1-i-draft-v1.pdf) and [TeX](sun-1-1-i-draft-v1.tex) are preserved as historical material with the error below.

### Correction in the change of anchors

The original [Markdown line 825](https://github.com/huiminZheng-collab/sun-conjecture-1-1-i-proof-candidate/blob/725ecd1d51fef9c37c929567efe1880a6916767a/sun_composite_reduction.md#L825) and [TeX line 1028](https://github.com/huiminZheng-collab/sun-conjecture-1-1-i-proof-candidate/blob/725ecd1d51fef9c37c929567efe1880a6916767a/sun-1-1-i-draft-v1.tex#L1028) incorrectly inferred that the order of $X$ in $\mathbb Z/n^2\mathbb Z$ is coprime to 7 from $\gcd(X,n)=7$ and $49\nmid n$. At $n=175$, $X=7$ has order $4375=7\cdot625$. This is a counterexample to that inference only.

For the affected anchors the two other differences satisfy $7Y=rX$ and $7Z=sX$ with $|r|,|s|\le8$. Multiply $\alpha Y+\beta Z=0$ by 7 once. Then $(\alpha r+\beta s)X=0$ and the absolute coefficient is at most $128<T^2<\operatorname{ord}(X)$, so the integer coefficient vanishes. See Section 10 of the English paper. No cancellation of 7 in the group is needed.

The revision also disambiguates the union over all lengths in (5), makes the position and median arguments explicit, and clarifies when the finite checker can use heavy-only comparisons or allow empty fibers. The code, certificates and numerical inputs are unchanged. The full replay for this revision matched [the v1 output](REPLAY.txt) after the v1 header.

### Building and checking this revision

Use a TeX Live installation with XeLaTeX, New TX, ctex and Fandol. Run each command twice in a working copy for the contents and references.

~~~text
xelatex -no-shell-escape -halt-on-error sun-1-1-i-v1.1-en.tex
xelatex -no-shell-escape -halt-on-error sun-1-1-i-v1.1-zh.tex
~~~

Run the full finite replay with Python 3.12 and assertions enabled as described in [README.md](README.md). The [manifest](SHA256SUMS.txt) covers every tracked file of this revision except the manifest itself. It records the published bytes. Rebuilt PDFs can differ in metadata. No journal submission, external peer review or formal verification is implied.

### 中文勘误

本版时间为北京时间 2026-12-25T18:26:00+08:00，对应 UTC 2026-12-25T10:26:00Z。初稿在奇合数 $173\le n<253$ 的换基准论证中误用了阶与 7 互素的断言。上例说明这一步不成立。现由同一分母的两个等式直接代入乘过一次 7 的三点关系，再由阶的下界推出整数系数为零。另澄清了式 (5) 的记号、分段取数和有限检查的适用条件。英文版按证明依赖重新编排，保留主论证，中文版另保留探索过程和冗余旁证。原始 v1 仅供对照。

---

## Archived v1 metadata

The following notes describe the [initial release](https://github.com/huiminZheng-collab/sun-conjecture-1-1-i-proof-candidate/tree/725ecd1d51fef9c37c929567efe1880a6916767a) only. The historical manifest is available [at the original commit](https://github.com/huiminZheng-collab/sun-conjecture-1-1-i-proof-candidate/blob/725ecd1d51fef9c37c929567efe1880a6916767a/SHA256SUMS.txt).

### 草稿 v1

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
