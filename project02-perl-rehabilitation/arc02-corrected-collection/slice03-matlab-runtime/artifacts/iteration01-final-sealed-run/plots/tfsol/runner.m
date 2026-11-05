pkg load control; graphics_toolkit('gnuplot'); set(0,'defaultfigurevisible','off'); pause('off');
cd('/private/tmp/problemarium matlab iteration01 final sealed run/plots/tfsol'); run('/private/tmp/problemarium matlab iteration01 final sealed run/problemarium-matlab-szw0zcnb/snapshot/Problems/12-Signals,-Transforms,-and-Transfer-Functions/011-Transfer-Function/tfsol.m'); drawnow;
figure(2); graphics_toolkit(gcf(),'gnuplot'); lines=findobj(gca,'type','line'); assert(~isempty(lines));
h=lines(1); tt=get(h,'xdata')(:); yy=get(h,'ydata')(:);
num=[1 110 1100 1000]; den=[1 2 52 51 50]; pp=roots(den); rr=polyval(num,pp)./(pp.*polyval(polyder(den),pp)); ref=20+real(sum(exp(tt*pp.').*rr.',2)); err=max(abs(yy-ref)); assert(err<1e-3);
print(figure(2),'/private/tmp/problemarium matlab iteration01 final sealed run/plots/tfsol/step.png','-dpng');
fid=fopen('/private/tmp/problemarium matlab iteration01 final sealed run/plots/tfsol/result.json','w');fputs(fid,jsonencode(struct('time_points',numel(tt),'max_abs_error',err,'steady_state',yy(end))));fclose(fid);
