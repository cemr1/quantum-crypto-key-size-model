# Quantum algorithms vs. classical cryptography: code

Code accompanying the article "Quantum Algorithms and the Resilience of Classical Cryptography: A Reproducible Model of Key-Size Security" (BIL 420/520, Fall 2026).
Tested with Python 3.11, Qiskit 2.6.2 and Cirq 1.7.0.

## Install

    pip install -r requirements.txt

(`dpkt` is only needed for the two pcap scripts.)

## Files

| File | What it does | Article section / table |
| --- | --- | --- |
| `grover_maxdepth_model.py` | The depth-limited Grover cost model G·D/MAXDEPTH, its calibration against Jaques et al. (corrected, 2023) and the NIST-formula comparison | 3.2, 3.3; 4.2 (Table 2) |
| `time_to_break.py` | Machines, qubits and wall-clock time under NIST's MAXDEPTH values and under time budgets; classical brute-force sensitivity | 3.4; 4.4 (Tables 4, 5) |
| `toy_circuits.py` | Toy Grover search (truth-table oracle) and QPE order finding for N=15 in Qiskit and Cirq | 3.1; 4.1 |
| `qpe_n21.py` | QPE order finding for N=21, a=2 in Qiskit and Cirq | 3.1; 4.1 |
| `tls_handshake_parser.py`, `pcap_stats.py` | Read TLS ClientHello/ServerHello key-exchange groups and packet statistics from a `.pcapng` (used on one test capture, which is not included) | 4.5 |

## How to reproduce the article's numbers

1. `python3 grover_maxdepth_model.py` prints the calibration check (nine key-size/MAXDEPTH cases, largest difference 1.56 bits; AES-128 at 2^40 and 2^64 matches exactly) and Table 2 of the article.
2. `python3 time_to_break.py` prints, in order: (A) results for NIST's MAXDEPTH values (log2 gates, machines, qubits, years at 1 µs per layer), (B) results when MAXDEPTH comes from a time budget, (C) classical brute-force times. It imports the `AES` table from `grover_maxdepth_model.py`, so keep both files in the same folder.
3. `python3 toy_circuits.py` and `python3 qpe_n21.py` reproduce Table 1 (toy Grover) and the QPE results (peaks at 0, 4, 8, 12 for N=15; P(denominator = 6) = 0.285 for N=21). The Qiskit/Cirq difference is at floating-point precision (about 1e-14 to 1e-13 depending on the machine; the N=21 script prints about 3e-8 because Qiskit works in single-precision here). Numpy may print harmless `RuntimeWarning` messages on some macOS setups.

## Notes

- All AES inputs (gate count G and depth D) come from Jaques et al. (EUROCRYPT 2020, ePrint 2019/1146, 2023 revision), Table 11 "this work"; published depth-limited costs are from their Table 14(a). The `AES` dictionary at the top of `grover_maxdepth_model.py` holds them.
- Table 4 of the article lists the published value for AES-128 at MAXDEPTH 2^96 (83.8 bits), while the model gives 82.8 bits; this 1-bit difference is shown in the calibration output (`diff -0.99`). Everything else in Tables 4 and 5 is the model's own output.
- The classical brute-force rates in `time_to_break.py` (part C) are illustrative assumptions without a source.
- Small simulations only check iteration counts and success probabilities; they say nothing about the cost of an AES oracle.
