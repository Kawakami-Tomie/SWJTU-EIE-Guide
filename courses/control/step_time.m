% Unit step of a first-order system, no Control System Toolbox required.
% Compare the exact solution with an independent forward Euler calculation.
for tau = [0.5 1 2]
    dt = tau / 1000;
    t = (0:5000) * dt;
    y = zeros(size(t));
    for k = 2:numel(t)
        y(k) = y(k-1) + (dt/tau) * (1-y(k-1));
    end
    reference = 1-exp(-t/tau);
    err = max(abs(y-reference));
    assert(err < 0.0002 && abs(y(1001) - (1-exp(-1))) < 0.0002);
    fprintf('tau = %.1f s, y(tau) = %.6f, y(5*tau) = %.6f, max error = %.6f\n', ...
        tau, y(1001), y(end), err);
end
