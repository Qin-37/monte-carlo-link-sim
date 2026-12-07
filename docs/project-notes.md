# Communication Laboratory Project II (simplified)

A small Monte Carlo simulator of a digital link, built for the Communication
Laboratory final experiment. It uses BPSK, QPSK and 16-QAM over AWGN and flat
Rayleigh fading, with MRC receive diversity for QPSK, and a short applications
section covering Wi-Fi, cellular and satellite links.

The emphasis is on size and transparency: the MATLAB script has **201
executable lines** (242 lines including comments and blanks), needs no
toolbox, and runs in about 55 s.

## What is in the project

```
Communication Labarotory Project II/
|- 01_Code/
|  |- monte_carlo_link.m        complete simulator (201 executable lines)
|  `- figures/                  three PNG figures + results.txt
|- 02_Figures/                  copies of the three figures + results.txt
|- 03_Report/
|  |- main.tex                  LaTeX report (article, 12 pt, A4)
|  |- main.pdf                  compiled report, 13 pages (16 references)
|  |- must_logo.png             title-page emblem
|  |- fig1 ... fig3.png   figures used by main.tex
|  `- Communication_Lab_Project_II_Presentation.pptx   21-slide deck
|- monte_carlo_link_code.pdf    source code as a PDF (5 pages, line numbers)
|- overleaf_upload.zip          main.tex + figures + logo
`- 00_README.md
```

## How to run

```
>> cd('01_Code')
>> monte_carlo_link
```

Requirements: MATLAB R2020a or newer, **no toolbox**. The script seeds the
Mersenne Twister with 2026, writes three figures at 300 dpi and a plain-text
table of all error counts and derived SNR values. Reduce `maxBits` or the
number of SNR points at the top of the script for a quick preview.

## What the code does (five blocks)

| block | content |
|---|---|
| 1 | parameters, output folder, random seed |
| 2 | inverse-CDF Rayleigh and Box-Muller Gaussian, KS test (Fig. 2) |
| 3 | AWGN BER for BPSK/QPSK/16-QAM (Fig. 3) |
| 4 | Rayleigh BER with MRC, QPSK (Fig. 4) |
| 5 | summary, SNR at BER = 1e-3, results.txt |
| -- | local functions: Gray mapper, ML/MRC detectors, theory, interpolation |

## Figures

| file | report | content |
|---|---|---|
| fig1_rng_validation.png | Fig. 2 | Rayleigh and Gaussian histograms with KS distance |
| fig2_ber_awgn.png | Fig. 3 | BPSK/QPSK/16-QAM over AWGN versus analysis |
| fig3_ber_rayleigh.png | Fig. 4 | QPSK with MRC, Nr = 1, 2, 4 |

The block diagram (report Fig. 1) is drawn in TikZ inside `main.tex`. The
applications section (report Section 6) uses Table 5 to map the same curves to
Wi-Fi, cellular and satellite scenarios.

## Key results (seed 2026)

| check | result |
|---|---|
| Rayleigh generator, KS distance | 0.0020 (5% critical 0.0030) |
| Gaussian generator, KS distance | 0.0019 (5% critical 0.0030) |
| BPSK / QPSK at 10 dB over AWGN | 3.0e-6 / 3.5e-6 (analysis 3.9e-6) |
| 16-QAM at 10 dB | 1.59e-3 (analysis 1.76e-3) |
| QPSK Rayleigh, BER 1e-3 | 23.8 / 11.0 / 4.1 dB for Nr = 1/2/4 |
| diversity gain, Nr = 4 vs 1 | 19.7 dB |
| uncoded thresholds at BER 1e-5 | 9.6 dB (BPSK/QPSK), 13.4 dB (16-QAM) |

## Compile the report

```
cd 03_Report
pdflatex main && pdflatex main
```

The bibliography is inline, so no BibTeX run is needed. The author and student
ID are already filled in.

## Scope and assumptions

The simulator works at symbol rate, after an ideal matched filter; there is no
pulse shaping, no coding, no channel estimation, and the receiver has perfect
CSI. These assumptions isolate the modulation, diversity and fading effects
that the experiment is designed to measure.
