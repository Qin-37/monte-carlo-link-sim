# Monte Carlo Digital Link Simulator

A compact Monte Carlo simulator of a digital communication link, written for a
communication laboratory final experiment.

- BPSK, QPSK and 16-QAM over **AWGN** and flat **Rayleigh** fading
- MRC receive diversity for QPSK
- **201 executable lines** of MATLAB, **no toolbox**, runs in about 55 s
- seeds the Mersenne Twister so every figure is reproducible

## What the code does

| block | content |
|---|---|
| 1 | parameters, output folder, random seed |
| 2 | inverse-CDF Rayleigh and Box-Muller Gaussian, KS test |
| 3 | AWGN BER for BPSK/QPSK/16-QAM versus analysis |
| 4 | Rayleigh BER with MRC, QPSK, Nr = 1, 2, 4 |
| 5 | summary, SNR at BER = 1e-3, `results.txt` |
| -- | local functions: Gray mapper, ML/MRC detectors, theory, interpolation |

## Layout

```
code/monte_carlo_link.m        complete simulator
code/figures/                  three PNG figures + results.txt
figures/                       copies used by the report
report/main.tex, main.pdf      LaTeX report, 13 pages, 16 references
report/deck.pptx               21-slide presentation
docs/code-listing.pdf          source with line numbers
```

## Run

```matlab
cd code
monte_carlo_link
```

Reduce `maxBits` or the number of SNR points at the top of the script for a
quick preview.
