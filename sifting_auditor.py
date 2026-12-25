import numpy as np

QBER_THRESHOLD = 0.11  # 11% security abort threshold


def sift_keys(
    alice_bases: np.ndarray,
    bob_bases: np.ndarray,
    alice_bits: np.ndarray,
    bob_bits: np.ndarray,
):
    """Keep only indices where Alice and Bob used the same basis."""
    mask = alice_bases == bob_bases
    return alice_bits[mask], bob_bits[mask]


def sample_bits(
    alice_sifted: np.ndarray,
    bob_sifted: np.ndarray,
    sample_fraction: float = 0.25,
    rng: np.random.Generator | None = None,
    threshold: float = QBER_THRESHOLD,
):
    """Publicly check k bits, compute QBER, raise alert if > threshold, pop checked bits."""
    if rng is None:
        rng = np.random.default_rng()

    n_sifted = len(alice_sifted)
    if n_sifted == 0:
        return np.array([], dtype=int), np.array([], dtype=int), 1.0, True

    k = max(1, int(round(n_sifted * sample_fraction)))
    k = min(k, n_sifted)
    sample_idx = rng.choice(n_sifted, size=k, replace=False)

    mismatches = int(np.sum(alice_sifted[sample_idx] != bob_sifted[sample_idx]))
    qber = mismatches / k
    intrusion_alert = qber > threshold

    keep_mask = np.ones(n_sifted, dtype=bool)
    keep_mask[sample_idx] = False

    return alice_sifted[keep_mask], bob_sifted[keep_mask], qber, intrusion_alert


def otp_encrypt(message: str, key_bits: np.ndarray) -> np.ndarray:
    msg_bits = np.array([int(b) for ch in message for b in f"{ord(ch):08b}"], dtype=int)
    if len(key_bits) < len(msg_bits):
        raise ValueError(f"Need {len(msg_bits)} key bits, got {len(key_bits)}. Increase N.")
    return msg_bits ^ key_bits[: len(msg_bits)]


def otp_decrypt(cipher_bits: np.ndarray, key_bits: np.ndarray) -> str:
    plain_bits = cipher_bits ^ key_bits[: len(cipher_bits)]
    chars = [
        chr(int("".join(str(b) for b in plain_bits[i : i + 8]), 2))
        for i in range(0, len(plain_bits), 8)
    ]
    return "".join(chars)   