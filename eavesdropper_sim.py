import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler

from bb84_channel import _extract_bit_from_counts


def eve_intercept(
    circuits: list[QuantumCircuit],
    p_eve: float = 1.0,
    rng: np.random.Generator | None = None,
) -> list[QuantumCircuit]:
    """Intercept qubits with probability p_eve, measure in random basis, resend."""
    if rng is None:
        rng = np.random.default_rng()
    if p_eve <= 0.0:
        return [qc.copy() for qc in circuits]

    updated = [qc.copy() for qc in circuits]
    intercept_jobs = []

    for i, qc in enumerate(circuits):
        if rng.random() < p_eve:
            eve_basis = int(rng.integers(0, 2))
            probe = qc.copy()
            if eve_basis == 1:
                probe.h(0)
            probe.measure_all()
            intercept_jobs.append((i, eve_basis, probe))

    if intercept_jobs:
        sampler = StatevectorSampler()
        results = sampler.run([item[2] for item in intercept_jobs], shots=1).result()
        for idx, (orig_i, eve_basis, _) in enumerate(intercept_jobs):
            eve_bit = _extract_bit_from_counts(results[idx].data.meas.get_counts())
            resent = QuantumCircuit(1)
            if eve_bit == 1:
                resent.x(0)
            if eve_basis == 1:
                resent.h(0)
            updated[orig_i] = resent

    return updated