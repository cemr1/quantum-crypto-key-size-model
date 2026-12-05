"""Section 4.4: wall-clock time and width of depth-limited Grover key search, and sensitivity to assumptions.
Oracle inputs: Jaques et al. (corrected), Table 11 'this work'. Assumptions are explicit parameters."""
import math
from grover_maxdepth_model import AES

SECONDS = {"1 day": 86400.0, "1 year": 365.25 * 86400}
T_LAYER = {"1 us": 1e-6, "1 ms": 1e-3}   # time per circuit depth layer (surface-code cycle scale; Gidney 2019/2025, Webster 2026)
WIDTH = {128: 5523, 192: 6099, 256: 10023}  # qubits per oracle copy, Table 11 / Table 9 (r matching the G, D used)
YEAR = 365.25 * 86400

def row(k, md_log2):
    g, d, _ = AES[k]
    s_log2 = max(0.0, 2 * (d - md_log2))                 # parallel machines S = (D/MAXDEPTH)^2
    w_log2 = s_log2 + math.log2(WIDTH[k])                # total qubits
    g_log2 = g + max(0.0, d - md_log2)                   # total gates, G*D/MAXDEPTH
    return g_log2, s_log2, w_log2

if __name__ == "__main__":
    print("A) NIST MAXDEPTH values, wall-clock of one run at 1 us per layer (log2 gates, log2 machines, log2 qubits, years)")
    for k in (128, 192, 256):
        for md in (40, 64, 96):
            g, s, w = row(k, md)
            d = min(AES[k][1], md)
            print(f"AES-{k} MD 2^{md}: G 2^{g:.1f}  S 2^{s:.1f}  W 2^{w:.1f}  time {2**d * 1e-6 / YEAR:.3g} yr")
    print("\nB) MAXDEPTH set by a time budget (one run, MAXDEPTH = T / t_layer)")
    for tl, t in T_LAYER.items():
        for tb, T in SECONDS.items():
            md = math.log2(T / t)
            out = " | ".join(f"AES-{k}: G 2^{row(k, md)[0]:.1f}, W 2^{row(k, md)[2]:.1f}" for k in (128, 192, 256))
            print(f"t_layer {tl}, budget {tb}: MAXDEPTH 2^{md:.1f} | {out}")
    print("\nC) Classical brute force on AES-128 (2^127 trials) for rate*machines assumptions")
    for rate, mach in [(1e9, 1e6), (1e9, 1e9), (1e12, 1e9)]:
        print(f"{rate:.0e} keys/s x {mach:.0e} machines: {2**127 / (rate * mach) / YEAR:.3g} years")
