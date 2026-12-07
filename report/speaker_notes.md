# Communication Laboratory Project II — Speaker Notes

Full script for the 21-slide deck. Approximate total: 19–20 minutes.

[Slide 1 · about 50 seconds]

Good morning, everyone. My name is Qin Zhengze, student ID 1230027642. Today I am presenting my Communication Laboratory final project: Simulation of a Communication System with Multiple Modulation Schemes — a Monte Carlo study of BPSK, QPSK and 16-QAM over AWGN and Rayleigh fading.

The idea is simple. Instead of treating BER formulas as black boxes, I built a small link that generates random bits, maps them to symbols, passes them through a channel, detects them, and counts the bit errors. Then I compare the simulated curves with the analytical references.

The complete simulator is 201 executable lines of MATLAB, uses no toolbox, and produces three figures in about one minute. I will show the framework, derive the reference formulas, go through each modulation with its code and result, and finish with three real applications. The presentation is organized so that every simulated curve is tied to a formula on the slide and to a practical scenario at the end.
[Slide 2 · about 35 seconds]

This is the content of the talk. We start with the system framework, then the random generators, then two short formula-derivation slides. After that, I will present four code-and-result slides: BPSK, QPSK, 16-QAM, and finally QPSK with Rayleigh fading and MRC. The last two parts are applications and conclusions.

I will spend most of the time on the derivation and on the four result slides, because that is where the link model, the code and the measured numbers come together.
[Slide 3 · about 15 seconds]

Part 1: the framework of the link.
[Slide 4 · about 1 minute 30 seconds]

This is the chain used in the project. The source produces independent, equally likely bits, and the Gray mapper converts each group of k bits into one complex symbol. Before the link runs, a KS test checks that the generated samples match the target CDF. The channel is either AWGN or flat Rayleigh fading. The receiver applies maximum-likelihood detection to the selected BPSK, QPSK or 16-QAM constellation, and the error counter compares the detected bits with the transmitted bits.

There are two channel models. In AWGN, the channel gain is simply one, and we add complex Gaussian noise. In the Rayleigh model, the channel gain h is complex Gaussian with unit variance, and it is constant over one symbol. For QPSK, I also generate one, two or four independent receive branches and combine them with maximal-ratio combining.

Two assumptions are important. The receiver knows the channel exactly, and there is no coding and no pulse shaping. That is deliberate: it isolates the three effects I want to measure — the modulation penalty, the fading loss, and the diversity gain. Before any BER point is computed, the random generators are tested, and every point is reported together with its error count. The counter records both the number of errors and the number of simulated bits, so each point carries a statistical uncertainty. This is also why the high-SNR markers are more scattered: fewer errors are collected there. All simulations run at symbol rate, after an ideal matched filter.
[Slide 5 · about 15 seconds]

Part 2: generators and BER derivations.
[Slide 6 · about 1 minute 40 seconds]

Why do I spend time on random numbers? Because a BER curve is a statistical estimate. If the generator has the wrong distribution, the curve still looks smooth and plausible, but it is simply wrong. So the generators are validated before the link is used.

The two built-in functions are the wrong objects. rand returns a uniform variable and randn returns a real Gaussian sample, while a Rayleigh fading gain is the magnitude of a complex Gaussian pair, and the noise is added later as a separate draw. Writing the transforms out also makes them testable, which the built-ins do not.

For Rayleigh fading I use the inverse CDF: draw u uniform and take r equal to the square root of minus two log of one minus u. For the Gaussian noise I use Box–Muller: z equals the square root of minus two log u, times cosine of two pi v. Both are one line of MATLAB, shown at the bottom left of this slide.

The KS test then compares the empirical CDF with the target one. The measured distances are 0.0020 for Rayleigh and 0.0019 for Gaussian, below the five-percent critical value of about 0.0030 for two hundred thousand samples. Both generators pass, so the randomness behind every later curve is statistically sound.
[Slide 7 · about 1 minute]

This page explains where the two transformations come from. The inversion principle says that if U is uniform and F is a continuous CDF, then F inverse of U has that CDF. For Rayleigh, F is one minus e to the minus r squared over two; solving u equals F gives the square-root formula. For Gaussian, Box–Muller uses two uniforms as radius and angle; the Jacobian turns the uniform density into the two-dimensional Gaussian density. That is why the code uses these formulas.
[Slide 8 · about 2 minutes]

Now let us derive the AWGN reference formulas. For BPSK, the transmitter sends plus or minus the square root of Eb. The noise sample is Gaussian with variance N0 over two in each real dimension. The decision threshold is zero. An error happens when the noise is large enough and has the opposite sign, so the error probability is the probability that the noise exceeds the square root of Eb. That is the Gaussian tail, which gives Q of the square root of two Eb over N0.

For QPSK, the signal has two independent BPSK axes, I and Q. Each axis carries one bit, and the total bit energy is split between them. At the same Eb over N0 per bit, the per-bit error probability is therefore the same as BPSK. That is why the blue and red curves coincide in the result.

For 16-QAM, we send four bits per symbol using sixteen points. The exact bit error depends on the bit mapping, so I use the standard Gray approximation. It is four over k, times one minus one over the square root of M, times Q of the square root of three gamma over M minus one. Here k is log-two of M, and gamma is the symbol SNR, equal to k times Eb over N0. The factor four over k comes from the number of bits per symbol; the three over M minus one comes from the minimum distance between constellation points. These three expressions are exactly the dashed reference curves used in the code. The Q-function is simply the tail probability of a standard Gaussian variable. For BPSK the factor of two comes from the real-valued signal; for QPSK the per-bit energy is half of the symbol energy, and the two factors cancel, which is why the BPSK and QPSK curves coincide. For 16-QAM, the approximation assumes independent I and Q decisions and a Gray mapping; at low SNR it is slightly optimistic.
[Slide 9 · about 1 minute]

The first derivation is Rayleigh fading. The channel gain h is complex Gaussian, so the squared magnitude of h is exponentially distributed. Given h, the instantaneous SNR is gamma equals the squared magnitude of h times Eb over N0, and the conditional error is Q of the square root of two gamma.

Averaging that conditional error over the exponential distribution gives one half times one minus the square root of gamma-bar over one plus gamma-bar. This is the slow one-over-gamma decay of the single-antenna curve, much slower than AWGN.
[Slide 10 · about 1 minute]

The second derivation is MRC. We receive Nr copies of the same symbol and combine them as z equals the sum of h-conjugate times y, divided by the sum of the squared magnitudes of h. The output SNR is the sum of the branch SNRs, and the sum of Nr exponential variables is Gamma-distributed.

Averaging the Gaussian tail over that Gamma distribution gives the closed form: one minus mu over two, to the power Nr, times a finite sum. The parameter mu is the square root of gamma-bar-b over one plus gamma-bar-b. The code evaluates this for one, two and four branches; at high SNR the slope is Nr, which is the diversity order.
[Slide 11 · about 15 seconds]

Part 3: the three modulation formats.
[Slide 12 · about 1 minute 30 seconds]

Now the code and result for BPSK. On the left, the mapper has a special case for M equal to two: the constellation is simply minus one and plus one, and the labels are zero and one. The detector is the shared maximum-likelihood rule: compute the squared distance from the received sample to every constellation point, and choose the closest one. The error counter then compares the detected label with the transmitted label.

On the right is the simulated BER. At ten decibels, the measured value is 3.0 times ten to the minus six, and the analytical value is 3.9 times ten to the minus six. The markers follow the dashed line over the whole range. At high SNR only a small number of errors are collected, so the last points show the expected statistical scatter. The stopping rule is two hundred errors or two million bits, whichever comes first, which keeps the relative uncertainty under control. BPSK carries one bit per symbol and is the reference against which the other formats are compared.

The three short bullets under the code sum up the format itself: BPSK uses the simplest possible detector, it is the most power-efficient coherent scheme, and it tolerates phase error better than the others, which is why it survives at very low SNR.
[Slide 13 · about 1 minute 30 seconds]

QPSK uses two bits per symbol. In the code, k is two, so there is one bit on the I axis and one bit on the Q axis. Each axis has two levels. The Gray encoder converts the two-bit label into the I and Q levels, the two levels are combined into one complex symbol, and the constellation is normalized to unit average energy.

The result at ten decibels is 3.5 times ten to the minus six, again against 3.9 times ten to the minus six from the formula. The important point is that QPSK has the same per-bit error rate as BPSK at the same Eb over N0, but it sends two bits per symbol instead of one. The Gray labelling also means that a nearest-point decision error usually flips only one bit, which is why the bit-error curve stays close to the BPSK curve. The symbol-error rate is higher than the bit-error rate, but this project counts bits, so the comparison with BPSK is direct.

The three short bullets under the code sum up the format itself: two bits per symbol at BPSK's per-bit power, independent I and Q axes so the BPSK error formula carries over, and a Gray mapping that turns one symbol error into one bit error.
[Slide 14 · about 1 minute 30 seconds]

16-QAM uses four bits per symbol. Now k is four, so there are two bits on each axis and four levels per axis. The same mapper builds a four-by-four grid, and the same maximum-likelihood detector is used.

At ten decibels, the measured BER is 1.59 times ten to the minus three, and the Gray approximation gives 1.76 times ten to the minus three. At a target of ten to the minus three, 16-QAM needs about 3.7 decibels more Eb over N0 than QPSK. That is the price of sending four bits instead of two. The gap between the markers and the dashed line at low SNR is the accuracy of the Gray approximation, not an error in the simulator. The reason for the penalty is geometric: sixteen points are packed into the same average energy, so the minimum distance between points is smaller than for QPSK, and a given noise level causes more decisions to cross a boundary.

The three short bullets under the code sum up the format itself: four bits per symbol, a smaller minimum distance because sixteen points share one energy budget, and therefore an SNR margin that limits it to well-conditioned links.
[Slide 15 · about 1 minute]

This page compares the three coherent formats. BPSK and QPSK lie on top of each other at the same Eb over N0, but QPSK carries two bits per symbol. 16-QAM carries four bits per symbol and pays about 3.7 decibels at ten to the minus three.

The table gives the uncoded thresholds at ten to the minus three and ten to the minus five: 6.8 and 9.6 decibels for BPSK and QPSK, 10.5 and 13.4 decibels for 16-QAM. So QPSK is a free doubling of rate, while 16-QAM is a deliberate power-for-rate trade. This ordering is exactly what rate adaptation uses.
[Slide 16 · about 1 minute 40 seconds]

This slide adds Rayleigh fading and MRC to QPSK. QPSK is chosen because it matches BPSK BER at twice the rate, has a closed-form Rayleigh average, and shares the square-QAM mapper and detector with 16-QAM. The code draws Nr independent complex Gaussian channel gains, applies them to the transmitted symbols, adds noise, and then combines the branches with the MRC rule. After that, the same maximum-likelihood detector and the same error counter are used. Only the channel and the combiner change.

At a BER of ten to the minus three, QPSK needs 23.8 decibels with one antenna, 11.0 decibels with two antennas, and 4.1 decibels with four antennas. The total gain from one to four branches is 19.7 decibels. It splits into 12.8 decibels from one to two branches, and 6.9 decibels from two to four. The second step is smaller because of diminishing returns. The markers sit on the closed-form curve over the whole range, including the deep-fade region. The single-branch curve decays slowly because a deep fade can make the instantaneous SNR very small; with two branches, the probability that both are in a deep fade at the same time is much lower, and with four branches it is lower again. That is the physical meaning of the 19.7-decibel gain.
[Slide 17 · about 15 seconds]

Part 4: applications. We map the same curves to Wi-Fi, cellular and satellite links.
[Slide 18 · about 1 minute 40 seconds]

Now I want to connect the curves to real systems. The same three formats appear in three very different applications.

First, wireless LAN. IEEE 802.11 systems use BPSK, QPSK and 16-QAM as their lowest-rate modes, together with coding and multiple antennas. A wideband OFDM channel is frequency selective, but each subcarrier is approximately flat, so my flat-Rayleigh model describes one subcarrier, and MRC describes a receive array. At a target of ten to the minus five, the uncoded thresholds are about 9.6 decibels for BPSK and QPSK, and 13.4 decibels for 16-QAM. Coding lowers these numbers, but their ordering is why rate adaptation drops from 16-QAM to QPSK at the edge of coverage.

Second, the cellular downlink. Cellular systems adapt between QPSK and 16-QAM, and higher orders, as the user moves through the cell. At the cell edge the signal is Rayleigh faded. The QPSK curve needs 23.8 decibels with one receive antenna, but only 11.0 decibels with two-branch MRC, and 4.1 decibels with four. This 19.7-decibel range is the quantitative case for receive diversity and beamforming in base stations and handsets. The 3.7-decibel gap between QPSK and 16-QAM is why the higher mode is scheduled only when the SINR margin is available.

Third, satellite and deep-space links. These are usually AWGN-dominated and use BPSK or QPSK because both work at low SNR with simple receivers. At ten to the minus five, uncoded BPSK needs about 9.6 decibels of Eb over N0. Deep-space standards add powerful coding, but this uncoded threshold still sets the relative ordering used in link and acquisition planning. In all three examples, coding and multiple antennas shift the absolute numbers, but they do not change the ordering of the curves, which is why this small simulator is still useful as a first design tool.
[Slide 19 · about 15 seconds]

Part 5: summary. I close with three simple conclusions.
[Slide 20 · about 1 minute]

Let me close with three simple conclusions rather than three numbers.

First, more branches are better. When one channel fades, the others keep the link alive, so diversity is the cheapest way to make a fading link dependable.

Second, higher order gives more bits but needs more power. Every extra bit has to be paid for in SNR, and no format escapes that exchange.

Third, a tested source makes a trustworthy curve. The randomness was validated before the link ran, which is why the markers can be compared with the theory.

And underneath all of it there is one chain: source, mapper, channel, detector. Only the constellation and the channel change.
[Slide 21 · about 20 seconds]

Thank you for your attention. I am happy to take any questions.
