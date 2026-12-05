"""QPE order finding for N=21, a=2 (true order r=6) in Qiskit and Cirq, t=8 counting qubits, 5 work qubits."""
import math, numpy as np, cirq
from fractions import Fraction
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from qiskit.circuit.library import UnitaryGate, QFTGate

N, A, T, NW = 21, 2, 8, 5
def U():
    M = np.zeros((2 ** NW, 2 ** NW))
    for y in range(2 ** NW): M[(A * y) % N if y < N else y, y] = 1
    return M
def qiskit_probs():
    qc = QuantumCircuit(T + NW); qc.x(T); qc.h(range(T))
    for j in range(T):
        qc.append(UnitaryGate(np.linalg.matrix_power(U(), 2 ** j)).control(1), [j] + list(range(T, T + NW)))
    qc.append(QFTGate(T).inverse(), range(T))
    return Statevector(qc).probabilities(list(range(T)))
def cirq_probs():
    cq = cirq.LineQubit.range(T); wq = cirq.LineQubit.range(T, T + NW)
    c = cirq.Circuit(cirq.X(wq[-1]))                              # work register = |1> (qubit order: last is LSB)
    c.append(cirq.H.on_each(*cq))
    for j in range(T):
        c.append(cirq.MatrixGate(np.linalg.matrix_power(U(), 2 ** j)).on(*wq).controlled_by(cq[j]))
    c.append(cirq.inverse(cirq.qft(*cq[::-1])))
    psi = cirq.Simulator().simulate(c).final_state_vector
    pr = (np.abs(psi) ** 2).reshape(2 ** T, 2 ** NW).sum(axis=1)
    return np.array([pr[int(format(i, f"0{T}b")[::-1], 2)] for i in range(2 ** T)])
pq, pc = qiskit_probs(), cirq_probs()
print("max |qiskit-cirq| =", float(np.abs(pq - pc).max()))
top = np.argsort(pq)[::-1][:8]
print("top outcomes (qiskit):")
for i in sorted(top, key=lambda i: -pq[i]):
    f = Fraction(i, 2 ** T).limit_denominator(N)
    print(f"  {i:>3} phase {i/2**T:.4f}  p_qiskit {pq[i]:.4f}  p_cirq {pc[i]:.4f}  cont.frac. {f}")
# probability that continued fractions give the true order 6 (denominator exactly 6)
p_r6 = sum(pq[i] for i in range(2 ** T) if Fraction(i, 2 ** T).limit_denominator(N).denominator == 6)
p_ok = sum(pq[i] for i in range(2 ** T) if pow(A, Fraction(i, 2 ** T).limit_denominator(N).denominator, N) == 1 and Fraction(i, 2 ** T).limit_denominator(N).denominator > 0 and i != 0)
print(f"P(denominator == 6) = {p_r6:.3f}; P(denominator is a valid period, i!=0) = {p_ok:.3f}")
print("gcd(2^3-1,21), gcd(2^3+1,21) =", math.gcd(2 ** 3 - 1, 21), math.gcd(2 ** 3 + 1, 21))
