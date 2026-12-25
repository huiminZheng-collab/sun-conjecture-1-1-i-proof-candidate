# On Sun’s Conjecture 1.1(i)

**指定长度的零和子列与模平方提升**　·　草稿 v1　·　待独立审查

[阅读中文 PDF](sun-1-1-i-draft-v1.pdf) · [主稿 Markdown](sun_composite_reduction.md) · [LaTeX 源码](sun-1-1-i-draft-v1.tex) · [复算日志](REPLAY.txt) · [版本信息](VERSION.md)

**北京时间 2026-12-25T15:49:24+08:00**

**UTC 2026-12-25T07:49:24Z**

This repository contains a computer-assisted proof candidate for part (i) of Conjecture 1.1 in [Zhi-Wei Sun, arXiv:2606.18234v5](https://arxiv.org/pdf/2606.18234v5#page=2). Given $2n-1$ integers, none divisible by $n>1$, the required subsequence has length $n$ or $n+1$ and sum divisible by $n$ but not by $n^2$. The mathematical reductions await independent review. The scripts check the finite cases and parameter bounds.

给定 $n>1$ 和 $2n-1$ 个都不被 $n$ 整除的整数，能否选出 $n$ 或 $n+1$ 个位置，使其和被 $n$ 整除而不被 $n^2$ 整除？

本仓库给出[猜想 1.1(i)](https://arxiv.org/pdf/2606.18234v5#page=2) 的一份计算机辅助证明草稿。尚待独立审查。没有处理猜想的其他分项。

## 阅读顺序

1. 先看[主稿最后的归纳与范围表](sun_composite_reduction.md#结论与复核路径)。在最小反例中，真因子可用归纳假设。给原列添一个位置使总和为零，便能用两组等长选择的共同补列比较实际和。
2. 回到[主稿](sun_composite_reduction.md)核对一次补全、大重数引理、统一高重数界和式 (6)、(7)。重点是不同阶段删点后剩余的数量，以及哪些比较可利用补点。
3. 当重数超过阈值的类恰有两个时，检查式 (10)、(11) 前后的分段论证。至少三个时，大参数使用式 (12) 至 (15)，小参数核对归一化及式 (16)。
4. [素数补证](sun_composite_reduction.md#素数补证不调用带点逆定理)沿用上述引理，素数下补全的稳定子分支更简单。[带点逆定理稿](sun_prime_pointed_lin_proof.md)是另一条沿用 Lin 第 3 至 6 节的路线。核查主稿无需先接受这个推广。

## 运行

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

## 研究说明

推导、撰写、编程和复核使用了 Kimi 与 OpenAI Codex 等 AI 工具。内部交叉检查不能代替外部同行评审。若发现疑点，请在引用处注明稿件版本、节名和公式编号。
