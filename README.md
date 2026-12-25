# BB84 Quantum Key Distribution and Eavesdropper Detector

Simulates BB84 key distribution in Python with Qiskit and detects
an eavesdropper using the Quantum Bit Error Rate (QBER).

## Files
- `main.py` - runs the project
- `bb84_channel.py` - Alice prepares qubits and Bob measures them
- `sifting_auditor.py` - matches bases and checks for errors
- `eavesdropper_sim.py` - simulates Eve's attack

## Run
```
pip install -r requirements.txt
python main.py
```

## Result
![QBER vs interception](images/qber_vs_eve.png)
