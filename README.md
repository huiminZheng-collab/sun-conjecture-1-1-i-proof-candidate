# On Sun’s Conjecture 1.1(i)

**[Read the English paper (PDF)](sun-1-1-i-v1.1-en.pdf)** · [English TeX](sun-1-1-i-v1.1-en.tex) · [中文修订稿](sun-1-1-i-v1.1-zh.pdf) · [中文 TeX](sun-1-1-i-v1.1-zh.tex) · [中文 Markdown](sun_composite_reduction.md)

**Zero sums of prescribed length modulo $n$ and their lifts modulo $n^2$**

Computer-assisted proof candidate · Draft 1.1 · 2026-12-25T10:26:00Z (2026-12-25T18:26:00+08:00)

Given $2n-1$ integers, none divisible by $n>1$, can we always choose $n$ or $n+1$ positions whose sum is divisible by $n$ but not by $n^2$? This is [Conjecture 1.1(i) of Zhi-Wei Sun](https://arxiv.org/pdf/2606.18234v5#page=2). The manuscript proposes a proof for all moduli. It covers only part (i) and awaits independent review.

**[Lean 4.36.0 proof](https://github.com/huiminZheng-collab/sun-conjecture-1-1-i-lean) · 2026-12-28.** The companion theorem [`Sun.Pilot.sunAllInt`](https://github.com/huiminZheng-collab/sun-conjecture-1-1-i-lean/blob/4b7731b4756ca6472674aa05c4827507a5135c8f/Glue/Sun39End.lean) proves part (i) for every $n\ge 2$. It uses a different argument for primes and its own finite certificates. The manuscript’s intermediate claims and Python checks still require separate review.

**Correction to v1.** The original Chinese draft made an incorrect assertion about the order of an element modulo $n^2$. The example $n=175$, $X=7$ gives order $4375$, a multiple of 7. Section 10 of the English paper supplies a different argument by clearing a single denominator. Both current editions include that correction. See the [revision record](VERSION.md) and [original v1 snapshot](https://github.com/huiminZheng-collab/sun-conjecture-1-1-i-proof-candidate/tree/725ecd1d51fef9c37c929567efe1880a6916767a).

## Guide to the argument

| English sections | What to check |
| --- | --- |
| 1–5 | Appending a position, common completions, the two critical block lengths and the uniform multiplicity bound |
| 6–7 | The cases of exactly two heavy residues, with attention to the positions used in the segment comparisons |
| 8–11 | Short relations, the change of anchors, integer intervals and the endpoint checks for intermediate moduli |
| 12–13 | Permitted comparisons at small moduli, coverage of the finite cases and certificate checking |
| 14 | The prime case and the assembly of the least-counterexample argument |

The [supplement on Lin’s inverse theorem](sun_prime_pointed_lin_proof.md) is a separate Chinese research note from v1. The main argument does not assume its conclusion.

## Reproduce the finite checks

From the repository root, run Python 3.12 with assertions enabled. Only the standard library is required.

~~~text
python -B sun_verify.py
~~~

For a shorter audit of the certificates and intermediate bounds, run the following individually.

~~~text
python -B sun_check_base.py
python -B sun_check_certificates.py
python -B sun_check_certificates.py --primes
python -B sun_parity_reserve_audit.py
~~~

The expected counts are 60,342 base certificates covering 337,617 multiplicity vectors, 139,079 composite support records and 20,523 prime support records. Equivalent choices of anchors may produce separate records. The checks establish finite consequences of the mathematical reductions. They do not verify the reductions themselves.

[Replay output](REPLAY.txt) · [Versions, changes and build instructions](VERSION.md) · [SHA-256 manifest](SHA256SUMS.txt)

Kimi and OpenAI Codex assisted with the mathematical work, writing, programming and review. No external peer review is claimed.

---

## 中文阅读说明

**指定长度的零和子列与模平方提升**　·　修订稿 v1.1　·　待独立审查

**[Lean 4.36.0 形式化证明](https://github.com/huiminZheng-collab/sun-conjecture-1-1-i-lean) · 2026-12-28**　定理 [`Sun.Pilot.sunAllInt`](https://github.com/huiminZheng-collab/sun-conjecture-1-1-i-lean/blob/4b7731b4756ca6472674aa05c4827507a5135c8f/Glue/Sun39End.lean) 已证明猜想 1.1(i) 对所有 $n\ge 2$ 成立。形式化证明在素数情形采用了不同的论证，并使用独立的一套有限证书。论文中的中间结论和 Python 检查仍需单独复核。

本版已修正初稿第 825 行关于元素阶与 7 互素的错误推断。两种语言的修订稿都改用一次清分母的证明。计算证书与程序沿用原版本。[勘误与版本记录](VERSION.md)中保留了初稿的固定链接。

### 阅读顺序

1. 先看[主稿最后的归纳与范围表](sun_composite_reduction.md#结论与复核路径)。在最小反例中，真因子可用归纳假设。给原列添一个位置使总和为零，便能用两组等长选择的共同补列比较实际和。
2. 回到[主稿](sun_composite_reduction.md)核对一次补全、大重数引理、统一高重数界和式 (6)、(7)。重点是不同阶段删点后剩余的数量，以及哪些比较可利用补点。
3. 当重数超过阈值的类恰有两个时，检查式 (10)、(11) 前后的分段论证。至少三个时，大参数使用式 (12) 至 (15)，小参数核对归一化及式 (16)。
4. [素数补证](sun_composite_reduction.md#素数补证不调用带点逆定理)沿用上述引理，素数下补全的稳定子分支更简单。[带点逆定理稿](sun_prime_pointed_lin_proof.md)是另一条沿用 Lin 第 3 至 6 节的路线。核查主稿无需先接受这个推广。

### 运行

在本目录用 Python 3.12 标准库运行，保持断言开启。全套命令包括原搜索、回归测试与第二套检查器。

~~~text
python -B sun_verify.py
~~~

若只复核证书和中等参数的取整边界，可分别运行下列命令。两份证书检查程序只使用标准库。

~~~text
python -B sun_check_base.py
python -B sun_check_certificates.py
python -B sun_check_certificates.py --primes
python -B sun_parity_reserve_audit.py
~~~

| 核对对象 | 范围 | 预期结果 |
| --- | --- | --- |
| 同余矛盾见证 | 4、6、8、9 | 60,342 个轨道，覆盖 337,617 组重数 |
| 合数重类支撑 | 27 个奇合数和 58 个偶数 | 139,079 条记录 |
| 素数重类支撑 | 11 至 113 的 26 个素数 | 20,523 条记录 |
| 中等参数的预留与端点 | 19 个奇合数、9 个素数和 64 个偶数 | 各档端点最小余量分别为 1、4、4 |

支撑按锚点归一化，等价记录可能重复。它们的条数不等于原始序列个数。两个检查器独立于生成器的实现，仍然使用主稿的数学前提。详见[证书说明](sun_composite_reduction.md#单独核对有限证明)。程序成功仅表示列出的有限步骤通过。

### 研究说明

推导、撰写、编程和复核使用了 Kimi 与 OpenAI Codex 等 AI 工具。内部交叉检查不能代替外部同行评审。若发现疑点，请在引用处注明稿件版本、节名和公式编号。
