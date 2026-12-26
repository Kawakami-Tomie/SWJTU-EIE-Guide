% Numerical check: first positive spectral zero of a rectangular pulse.
% No additional toolboxes or input files. Run pulse_null from this directory.
fs = 8000;
nfft = 8000;
for width_ms = [2 4 8]
    count = round(fs * width_ms / 1000);
    samples = zeros(1,nfft);
    samples(1:count) = 1;
    a = abs(fft(samples)) / count;
    first_zero = find(a(2:nfft/2+1) < 1e-10,1,'first');
    assert(~isempty(first_zero));
    measured = first_zero * fs / nfft;
    expected = fs / count;
    assert(abs(measured-expected) < 1e-9);
    fprintf('%d ms : first zero = %.0f Hz\n',width_ms,measured);
end
