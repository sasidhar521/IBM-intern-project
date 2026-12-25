import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.primitives import StatevectorSampler
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error, ReadoutError


def generate_bits_and_bases(n: int, rng: np.random.Generator):
    """Generate random bits (0/1) and random bases (0=Z/+, 1=X/x)."""
    bits = rng.integers(0, 2, size=n)
    bases = rng.integers(0, 2, size=n)
    return bits, bases


def encode_message(bits: np.ndarray, bases: np.ndarray) -> list[QuantumCircuit]:
    """Alice's encoder: Z-basis (+): |0> or |1>; X-basis (x): |+> or |->."""
    circuits = []
    for bit, basis in zip(bits, bases):
        qc = QuantumCircuit(1)
        if bit == 1:
            qc.x(0)
        if basis == 1:
            qc.h(0)
        circuits.append(qc)
    return circuits


def _extract_bit_from_counts(counts: dict) -> int:
    bitstring = next(iter(counts.keys())).replace(" ", "")
    return int(bitstring[-1])


def measure_message(
    circuits: list[QuantumCircuit],
    bob_bases: np.ndarray,
    noise_model: NoiseModel | None = None,
) -> np.ndarray:
    """Bob's receiver: rotate X-basis back with H, measure_all, batch shots=1."""
    meas_circuits = []
    for qc, basis in zip(circuits, bob_bases):
        c = qc.copy()
        if basis == 1:
            c.h(0)
        c.measure_all()
        meas_circuits.append(c)

    if noise_model is None:
        sampler = StatevectorSampler()
        results = sampler.run(meas_circuits, shots=1).result()
        bob_bits = [
            _extract_bit_from_counts(results[i].data.meas.get_counts())
            for i in range(len(meas_circuits))
        ]
    else:
        sim = AerSimulator(noise_model=noise_model)
        t_circuits = transpile(meas_circuits, sim)
        counts_list = sim.run(t_circuits, shots=1).result().get_counts()
        if not isinstance(counts_list, list):
            counts_list = [counts_list]
        bob_bits = [_extract_bit_from_counts(c) for c in counts_list]

    return np.array(bob_bits, dtype=int)


def build_hardware_noise_model(error_rate: float = 0.02) -> NoiseModel:
    """2% single-qubit depolarizing gate error + 2% readout error."""
    noise_model = NoiseModel()
    gate_err = depolarizing_error(error_rate, 1)
    noise_model.add_all_qubit_quantum_error(gate_err, ["x", "h"])

    readout_err = ReadoutError([
        [1.0 - error_rate, error_rate],
        [error_rate, 1.0 - error_rate],
    ])
    noise_model.add_all_qubit_readout_error(readout_err)
    return noise_model