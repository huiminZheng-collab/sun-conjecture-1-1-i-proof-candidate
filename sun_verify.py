"""Replay the proof's finite checks with Python 3.12 and the standard library."""
from pathlib import Path
from subprocess import run
from sys import executable
from ast import literal_eval


ROOT = Path(__file__).resolve().parent


def invoke(name, *args):
    print("Running", name, *args, flush=True)
    result = run([executable, "-B", str(ROOT/(name+".py")), *args],
                 cwd=ROOT, capture_output=True, text=True)
    if result.returncode:
        print(result.stdout[-1500:],result.stderr[-1500:],flush=True)
        result.check_returncode()
    return result.stdout.splitlines()


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    small = invoke("sun_composite_exact","4","6","8","9")
    assert len(small)==4 and all("feasible bad lift: None" in x for x in small)
    print(*small,sep="\n",flush=True)
    print(*invoke("sun_check_base"),sep="\n",flush=True)
    exceptional = invoke("sun_even_exception")
    assert exceptional == [f"{n} {v} profiles rejected"
                           for n,v in [(12,4),(18,36),(24,384),(30,750)]]
    print(*exceptional,sep="\n",flush=True)
    for script,log,nmod,total in [
            ("sun_even_low","sun_even_10_38",15,20678),
            ("sun_even_supports","sun_even_40_124",43,83526),
            ("sun_heavy_supports","sun_odd_check",27,34875)]:
        lines=invoke(script)
        assert lines==(ROOT/(log+".txt")).read_text(encoding="utf8").splitlines()
        assert len(lines)==nmod and all(x.endswith("failures 0 []") for x in lines)
        assert sum(sum(literal_eval(x[x.index("{"):x.index("}")+1]).values())
                   for x in lines)==total
        print("Matched",log,nmod,total,flush=True)
    for name in ["sun_support_audit","sun_parity_reserve_audit","sun_reduction_bounds"]:
        print(*invoke(name),sep="\n",flush=True)
    print(invoke("sun_check_certificates")[-1],flush=True)
    print(invoke("sun_check_certificates","--primes")[-1],flush=True)
    print("Finite checks reproduced. The mathematical reductions require separate review.")


if __name__ == "__main__":
    main()
