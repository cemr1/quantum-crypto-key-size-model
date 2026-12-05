"""Toy Grover (truth-table oracle for a toy cipher) and QPE order-finding (N=15, a=7) in Qiskit and Cirq."""
import math, numpy as np
import cirq
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from qiskit.circuit.library import UnitaryGate, QFTGate, DiagonalGate
from qiskit import transpile

# ---------- toy cipher: E_k(p) = SBOX[(p ^ k) & mask] ^ k  (k-bit block, k-bit key) ----------
def toy_cipher(k, key, p, sbox):
    return sbox[(p ^ key)] ^ key

def make_instance(k, secret, seed=1):
    rng = np.random.default_rng(seed)
    sbox = list(rng.permutation(2 ** k))
    p = 3 % (2 ** k)
    c = toy_cipher(k, secret, p, sbox)
    marked = [x for x in range(2 ** k) if toy_cipher(k, x, p, sbox) == c]  # keys consistent with 1 pair
    return marked

def grover_theory(N, M, r):
    th = math.asin(math.sqrt(M / N)); return math.sin((2 * r + 1) * th) ** 2

def grover_qiskit(k, marked, r):
    qc = QuantumCircuit(k); qc.h(range(k))
    for _ in range(r):
        d = np.ones(2 ** k); d[marked] = -1                      # oracle: phase flip on marked keys
        qc.append(DiagonalGate(list(d)), range(k))
        qc.h(range(k)); qc.append(DiagonalGate([1] + [-1] * (2 ** k - 1)), range(k)); qc.h(range(k))  # diffusion
    p = Statevector(qc).probabilities()
    return sum(p[m] for m in marked), transpile(qc, basis_gates=['u', 'cx'], optimization_level=0).depth()

def grover_cirq(k, marked, r):
    q = cirq.LineQubit.range(k); c = cirq.Circuit(cirq.H.on_each(*q))
    d = np.ones(2 ** k); d[marked] = -1
    for _ in range(r):
        c.append(cirq.MatrixGate(np.diag(d)).on(*q))
        c.append(cirq.H.on_each(*q)); c.append(cirq.MatrixGate(np.diag([1] + [-1] * (2 ** k - 1))).on(*q)); c.append(cirq.H.on_each(*q))
    psi = cirq.Simulator().simulate(c).final_state_vector
    p = np.abs(psi) ** 2
    return float(sum(p[m] for m in marked))

# ---------- QPE order finding: U|y> = |7y mod 15>, 4 work qubits, t counting qubits ----------
def U_matrix(a, N, n=4):
    M = np.zeros((2 ** n, 2 ** n))
    for y in range(2 ** n): M[(a * y) % N if y < N else y, y] = 1
    return M

def qpe_qiskit(a, N, t):
    n = 4; qc = QuantumCircuit(t + n)
    qc.x(t)                                                     # work register = |1>
    qc.h(range(t))
    for j in range(t):
        Uj = np.linalg.matrix_power(U_matrix(a, N), 2 ** j)
        qc.append(UnitaryGate(Uj).control(1), [j] + list(range(t, t + n)))
    qc.append(QFTGate(t).inverse(), range(t))
    p = Statevector(qc).probabilities(list(range(t)))
    return p

def qpe_cirq(a, N, t):
    n = 4; cq = cirq.LineQubit.range(t); wq = cirq.LineQubit.range(t, t + n)
    c = cirq.Circuit(cirq.X(wq[0]))                              # |0001> (qubit order: wq[0] is MSB)
    c.append(cirq.H.on_each(*cq))
    for j in range(t):
        Uj = np.linalg.matrix_power(U_matrix(a, N), 2 ** j)
        c.append(cirq.MatrixGate(Uj).on(*wq).controlled_by(cq[j]))
    c.append(cirq.inverse(cirq.qft(*cq[::-1])))
    psi = cirq.Simulator().simulate(c).final_state_vector.reshape([2] * (t + n))
    pr = (np.abs(psi) ** 2).reshape(2 ** t, 2 ** n).sum(axis=1)
    # Cirq's big-endian counting order: reverse bits to compare with Qiskit's little-endian
    return np.array([pr[int(format(i, f"0{t}b")[::-1], 2)] for i in range(2 ** t)])

if __name__ == "__main__":
    print("GROVER (1 plaintext-ciphertext pair, truth-table oracle)")
    print("k  |marked| r  theory  qiskit  cirq  depth(qiskit)")
    for k in (4, 6, 8, 10):
        marked = make_instance(k, secret=5 % 2 ** k)
        N, M = 2 ** k, len(marked)
        r = max(1, math.floor(math.pi / 4 * math.sqrt(N / M)))
        pq, dep = grover_qiskit(k, marked, r); pc = grover_cirq(k, marked, r)
        print(f"{k:<2} {M:<8} {r:<2} {grover_theory(N, M, r):.4f}  {pq:.4f}  {pc:.4f}  {dep}")
    print("\nQPE order finding N=15, a=7 (true order r=4), t=4 counting qubits")
    pq, pc = qpe_qiskit(7, 15, 4), qpe_cirq(7, 15, 4)
    for i in range(16):
        if pq[i] > 1e-6 or pc[i] > 1e-6: print(f"  outcome {i:>2} (phase {i/16:.4f})  qiskit {pq[i]:.4f}  cirq {pc[i]:.4f}")
    print("max |qiskit-cirq| =", float(np.abs(pq - pc).max()))
    print("gcd(7^(4/2)±1, 15) =", math.gcd(7 ** 2 - 1, 15), math.gcd(7 ** 2 + 1, 15))
