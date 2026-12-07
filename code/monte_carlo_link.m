%% =====================================================================
%  COMMUNICATION LABORATORY - FINAL PROJECT II
%  Monte Carlo simulation of BPSK, QPSK and 16-QAM over AWGN and flat
%  Rayleigh fading with MRC receive diversity.
%
%  MATLAB R2020a or newer.  No toolbox is required.
%  Run:  >> monte_carlo_link
%  Writes: figures/fig1..fig3.png and figures/results.txt
%% =====================================================================

clear; close all; clc
rng(2026,'twister'); warning('off','MATLAB:graphics:axestoolbar:PrintWarning'); t0 = tic;

rootDir = fileparts(mfilename('fullpath'));
if isempty(rootDir), rootDir = pwd; end
outDir = fullfile(rootDir,'figures');
if ~exist(outDir,'dir'), mkdir(outDir); end

% ------------------------------ parameters ---------------------------
EbN0awgn = 0:2:10; EbN0ray = 0:2:26;  % dB
NrList   = [1 2 4];              % receive antennas
maxBits = 2e6;  targetErr = 200;
chunkSym = 2e4;
col = [0.00 0.45 0.74; 0.85 0.33 0.10; 0.47 0.67 0.19];

fprintf('Communication Laboratory Project II - simplified simulator\n\n');

%% 1. RANDOM SOURCE: INVERSE-CDF RAYLEIGH AND BOX-MULLER GAUSSIAN
Nmc = 2e5;
u1 = rand(Nmc,1);
rRay = sqrt(-2*log(1-u1));
zGauss = sqrt(-2*log(u1)).*cos(2*pi*rand(Nmc,1));

Dray = ksdist(rRay,@(x) 1-exp(-x.^2/2));
Dgauss = ksdist(zGauss,@(x) 0.5*(1+erf(x/sqrt(2))));

fprintf('[1] RNG validation (N = %d)\n',Nmc);
fprintf('    Rayleigh inverse CDF : KS D = %.4f (critical %.4f)\n',Dray,1.36/sqrt(Nmc));
fprintf('    Gaussian Box-Muller  : KS D = %.4f (critical %.4f)\n\n',Dgauss,1.36/sqrt(Nmc));

f1 = figure('Color','w','Position',[80 80 950 360]);
tiledlayout(1,2,'Padding','compact','TileSpacing','compact');
nexttile
histogram(rRay,linspace(0,5,41),'Normalization','pdf', ...
          'FaceColor',col(1,:),'EdgeColor','w'); hold on
rr = linspace(0,5,300); plot(rr,rr.*exp(-rr.^2/2),'k--','LineWidth',1.3); grid on
xlabel('r'); ylabel('density'); title('(a) Rayleigh, inverse CDF')
legend('histogram','f_R(r)=r e^{-r^2/2}','Location','northeast')
text(2.8,0.52,sprintf('D = %.4f',Dray),'FontSize',9, ...
     'BackgroundColor','w','EdgeColor',[0.7 0.7 0.7])

nexttile
histogram(zGauss,linspace(-4,4,49),'Normalization','pdf', ...
          'FaceColor',col(3,:),'EdgeColor','w'); hold on
zz = linspace(-4,4,300); plot(zz,exp(-zz.^2/2)/sqrt(2*pi),'k--','LineWidth',1.3); grid on
xlabel('z'); ylabel('density'); title('(b) Gaussian, Box-Muller')
legend('histogram','N(0,1)','Location','northeast')
text(-3.7,0.31,sprintf('D = %.4f',Dgauss),'FontSize',9, ...
     'BackgroundColor','w','EdgeColor',[0.7 0.7 0.7])
exportgraphics(f1,fullfile(outDir,'fig1_rng_validation.png'),'Resolution',300);

%% 2. BER OVER AWGN: BPSK, QPSK AND 16-QAM
mods = {2,'BPSK'; 4,'QPSK'; 16,'16-QAM'};
awgnRows = {};
f2 = figure('Color','w','Position',[90 90 760 460]); hold on; grid on; box on
leg = {};
for q = 1:3
    M = mods{q,1}; name = mods{q,2}; k = log2(M);
    [C,L] = qam_const(M);
    ber = nan(size(EbN0awgn)); nerr = zeros(size(EbN0awgn)); nbits = nerr;
    for i = 1:numel(EbN0awgn)
        [ber(i),nerr(i),nbits(i)] = sim_awgn(C,L,k,EbN0awgn(i), ...
                                             maxBits,targetErr,chunkSym);
        awgnRows(end+1,:) = {name,EbN0awgn(i),ber(i),nerr(i),nbits(i)};
    end
    good = nerr >= 10;
    semilogy(EbN0awgn(good),ber(good),'o-','Color',col(q,:), ...
             'MarkerFaceColor',col(q,:),'MarkerSize',4,'LineWidth',1.2);
    gth = linspace(min(EbN0awgn),max(EbN0awgn),200);
    semilogy(gth,arrayfun(@(x) ber_awgn(M,10^(x/10)*k),gth),'--', ...
             'Color',col(q,:),'LineWidth',0.9);
    leg{end+1} = sprintf('%s simulation',name);
    leg{end+1} = sprintf('%s analysis',name);
end
xlabel('E_b/N_0 (dB)'); ylabel('bit error rate')
set(gca,'YScale','log')
xlim([0 10]); ylim([1e-6 0.6]); title('BPSK, QPSK and 16-QAM over AWGN')
legend(leg,'Location','southwest','FontSize',8)
exportgraphics(f2,fullfile(outDir,'fig2_ber_awgn.png'),'Resolution',300);

%% 3. BER OVER RAYLEIGH FADING WITH MRC (QPSK)
M = 4; k = log2(M); [C,L] = qam_const(M);
f3 = figure('Color','w','Position',[100 100 760 460]); hold on; grid on; box on
leg = {};
divSnr = nan(1,numel(NrList));
for q = 1:numel(NrList)
    Nr = NrList(q);
    ber = nan(size(EbN0ray)); nerr = zeros(size(EbN0ray)); nbits = nerr;
    for i = 1:numel(EbN0ray)
        [ber(i),nerr(i),nbits(i)] = sim_rayleigh(C,L,k,Nr,EbN0ray(i), ...
                                                 maxBits,targetErr,chunkSym);
    end
    good = nerr >= 10;
    bb = ber(good); ee = EbN0ray(good);
    [bb,o] = sort(bb,'descend');
    divSnr(q) = interp1(log10(bb),ee(o),log10(1e-3));
    semilogy(EbN0ray(good),ber(good),'o-','Color',col(q,:), ...
             'MarkerFaceColor',col(q,:),'MarkerSize',4,'LineWidth',1.2);
    gth = linspace(min(EbN0ray),max(EbN0ray),200);
    semilogy(gth,arrayfun(@(x) ber_ray_qpsk(Nr,x),gth),'--', ...
             'Color',col(q,:),'LineWidth',0.9);
    leg{end+1} = sprintf('N_r = %d, simulation',Nr);
    leg{end+1} = sprintf('N_r = %d, analysis',Nr);
end
xlabel('E_b/N_0 (dB)'); ylabel('bit error rate')
set(gca,'YScale','log')
xlim([0 26]); ylim([1e-6 0.5]); title('QPSK with MRC receive diversity')
legend(leg,'Location','southwest','FontSize',8)
exportgraphics(f3,fullfile(outDir,'fig3_ber_rayleigh.png'),'Resolution',300);

%% 4. NUMERICAL SUMMARY
gain = divSnr(1)-divSnr(end);
fprintf('[2] QPSK Rayleigh, BER = 1e-3\n');
for q = 1:numel(NrList)
    fprintf('    N_r = %d : %.2f dB\n',NrList(q),divSnr(q));
end
fprintf('    diversity gain N_r=4 vs 1 : %.2f dB\n',gain);

fid = fopen(fullfile(outDir,'results.txt'),'w');
fprintf(fid,'COMMUNICATION LABORATORY - FINAL PROJECT II (SIMPLIFIED)\n');
fprintf(fid,'MATLAB %s, seed 2026, generated %s\n\n',version('-release'),datestr(now,31));
fprintf(fid,'1. RNG VALIDATION (N = %d)\n',Nmc);
fprintf(fid,'   Rayleigh KS D = %.4f (critical %.4f)\n',Dray,1.36/sqrt(Nmc));
fprintf(fid,'   Gaussian KS D = %.4f (critical %.4f)\n\n',Dgauss,1.36/sqrt(Nmc));

fprintf(fid,'2. BER OVER AWGN\n');
fprintf(fid,'   %-8s %8s %12s %10s %12s\n','scheme','Eb/N0','BER','errors','bits');
for r = 1:size(awgnRows,1)
    fprintf(fid,'   %-8s %8.0f %12.3e %10.0f %12.0f\n',awgnRows{r,:});
end
fprintf(fid,'\n');

fprintf(fid,'3. QPSK OVER RAYLEIGH WITH MRC, BER = 1e-3\n');
for q = 1:numel(NrList)
    fprintf(fid,'   N_r = %d : %.2f dB\n',NrList(q),divSnr(q));
end
fprintf(fid,'   diversity gain: %.2f dB\n\n',gain);
fprintf(fid,'4. TOTAL RUN TIME %.1f s\n',toc(t0));
fclose(fid);

fprintf('\n[3] Figures written to %s; %.1f s total\n',outDir,toc(t0));

%% =====================================================================
%  LOCAL FUNCTIONS
%% =====================================================================
function D = ksdist(x,Ftheory)
x = sort(x(:)); n = numel(x);
D = max(abs((1:n)'/n - Ftheory(x)));
end

function [C,L] = qam_const(M)
% Gray-coded square QAM, unit average energy. M = 2, 4, 16.
k = log2(M);
if M == 2
    C = [-1;1]; L = [0;1]; return
end
kI = k/2; Lv = 2^kI;
C = zeros(M,1); L = zeros(M,k);
for v = 0:M-1
    b = dec2bin(v,k)-'0';
    vI = b(1:kI)*(2.^(kI-1:-1:0).');
    vQ = b(kI+1:end)*(2.^(kI-1:-1:0).');
    xI = 2*gray_enc(vI)-(Lv-1);
    xQ = 2*gray_enc(vQ)-(Lv-1);
    C(v+1) = xI + 1j*xQ;
    L(v+1,:) = b;
end
C = C/sqrt(mean(abs(C).^2));
end

function g = gray_enc(v)
g = bitxor(v,bitshift(v,-1));
end

function Pb = ber_awgn(M,gamma)
if M == 2
    Pb = 0.5*erfc(sqrt(gamma));
else
    Pb = (4/log2(M))*(1-1/sqrt(M))*0.5* ...
         erfc(sqrt(3*gamma/(2*(M-1))));
end
end

function Pb = ber_ray_qpsk(Nr,EbN0dB)
gbar = 10^(EbN0dB/10)*2;              % average Es/N0 per branch
mu = sqrt((gbar/2)/(1+gbar/2));       % equivalent BPSK branch SNR
Pb = ((1-mu)/2)^Nr;
s = 0;
for k = 0:Nr-1
    s = s + nchoosek(Nr-1+k,k)*((1+mu)/2)^k;
end
Pb = Pb*s;
end

function [ber,nerr,nbits] = sim_awgn(C,L,k,EbN0dB,maxBits,targetErr,chunkSym)
gamma = 10^(EbN0dB/10)*k;
sig = sqrt(1/(2*gamma));
nerr = 0; nbits = 0;
while nbits < maxBits && nerr < targetErr
    N = min(chunkSym,ceil((maxBits-nbits)/k));
    if N < 1, break; end
    b = randi([0 1],N*k,1);
    B = reshape(b,k,N).';
    v = B*(2.^(k-1:-1:0).');
    r = C(v+1) + sig*(randn(N,1)+1j*randn(N,1));
    [~,idx] = min(abs(r-C.').^2,[],2);
    nerr = nerr + sum(L(v+1,:) ~= L(idx,:),'all');
    nbits = nbits + N*k;
end
ber = nerr/nbits;
end

function [ber,nerr,nbits] = sim_rayleigh(C,L,k,Nr,EbN0dB,maxBits,targetErr,chunkSym)
gamma = 10^(EbN0dB/10)*k;
sig = sqrt(1/(2*gamma));
nerr = 0; nbits = 0;
while nbits < maxBits && nerr < targetErr
    N = min(chunkSym,ceil((maxBits-nbits)/k));
    if N < 1, break; end
    b = randi([0 1],N*k,1);
    B = reshape(b,k,N).';
    v = B*(2.^(k-1:-1:0).');
    s = C(v+1).';
    h = (randn(Nr,N)+1j*randn(Nr,N))/sqrt(2);
    y = h.*s + sig*(randn(Nr,N)+1j*randn(Nr,N));
    z = sum(conj(h).*y,1)./sum(abs(h).^2,1);
    [~,idx] = min(abs(z.'-C.').^2,[],2);
    nerr = nerr + sum(L(v+1,:) ~= L(idx,:),'all');
    nbits = nbits + N*k;
end
ber = nerr/nbits;
end
