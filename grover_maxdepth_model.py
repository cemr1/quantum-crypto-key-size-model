"""Depth-limited parallel Grover model (MAXDEPTH). Assumptions are explicit inputs.

Model (Eq. 1 of the article): if the circuit depth D exceeds MAXDEPTH, the search is split over x^2 machines
(x = D / MAXDEPTH) that each run G/x gates, so the total cost is G * D / MAXDEPTH (G = gates of one full-depth run).
Inputs G and D are the AES Grover-oracle costs of Jaques et al. (EUROCRYPT 2020), corrected revision
(ePrint 2019/1146, 2023), Table 11 'this work'; published depth-limited costs are from their Table 14(a).

Run:  python3 grover_maxdepth_model.py     (prints the calibration check and Table 2 of the article)
"""
import math

def grover_cost_GD(log2_G, log2_D, maxdepth_log2):
    """Total gates (log2) with a depth limit: G * D / MAXDEPTH if D > MAXDEPTH, else G (no parallelization needed)."""
    return log2_G + max(0.0, log2_D - maxdepth_log2)

# k: (log2 G, log2 D, {MAXDEPTH_log2: published log2 G-cost, Table 14(a)})
AES = {
    128: (math.log2(1.70) + 82,  math.log2(1.27) + 75,  {40: math.log2(1.08) + 118, 64: math.log2(1.08) + 94,  96: math.log2(1.69) + 83}),
    192: (math.log2(1.92) + 114, math.log2(1.46) + 107, {40: math.log2(1.37) + 182, 64: math.log2(1.37) + 158, 96: math.log2(1.87) + 127}),
    256: (math.log2(1.17) + 148, math.log2(1.14) + 140, {40: math.log2(1.81) + 246, 64: math.log2(1.81) + 222, 96: math.log2(1.34) + 192}),
}
NIST_FORMULA = {128: 170, 192: 233, 256: 298}  # NIST (2016): G-cost = 2^x / MAXDEPTH, i.e. log2 cost = x - log2(MAXDEPTH)

def crosscheck():
    """Section 3.3: model (G*D/MAXDEPTH) against the published depth-limited costs."""
    print("log2 G-cost: model (G*D/MAXDEPTH) vs published Table 14(a)")
    worst = 0.0
    for k, (g, d, pub) in AES.items():
        for md, p in pub.items():
            m = grover_cost_GD(g, d, md); worst = max(worst, abs(m - p))
            print(f"AES-{k} MAXDEPTH 2^{md}: model {m:6.1f}  paper {p:6.1f}  diff {m - p:+.2f}")
    print(f"largest absolute difference: {worst:.2f} bits")

def table1():
    """Section 4.2, article Table 2: NIST 2016 formula vs corrected circuits (published values), log2 gates."""
    print("\nArticle Table 2: log2 gates | halving rule | NIST formula at 2^40, 2^64, 2^96 | corrected circuits at 2^40, 2^64, 2^96")
    for k, (g, d, pub) in AES.items():
        nist = [NIST_FORMULA[k] - md for md in (40, 64, 96)]
        corr = [pub[md] for md in (40, 64, 96)]
        print(f"AES-{k}: {k // 2:>3} | " + " ".join(f"{x:6.1f}" for x in nist) + " | " + " ".join(f"{x:6.1f}" for x in corr))

if __name__ == "__main__":
    crosscheck()
    table1()
