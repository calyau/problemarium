pkg load control; graphics_toolkit('gnuplot'); set(0,'defaultfigurevisible','off'); pause('off');
cd('/private/tmp/problemarium matlab iteration01 final sealed run/plots/xp4'); run('/private/tmp/problemarium matlab iteration01 final sealed run/problemarium-matlab-szw0zcnb/snapshot/Problems/13-Controls/001-Rooftop-Antenna/xp4.m'); drawnow;
expected=pole(sys); figure(1); graphics_toolkit(gcf(),'gnuplot'); subplot(211); lines=findobj(gca,'type','line');
assert(~isempty(lines)); found=[]; marker='';
for j=1:numel(lines); x=get(lines(j),'xdata'); y=get(lines(j),'ydata'); if numel(x)==numel(expected); found=x(:)+1i*y(:); marker=get(lines(j),'marker'); break; end; end
assert(numel(found)==numel(expected)); assert(max(abs(sort(real(found))-sort(real(expected))))<1e-10); assert(max(abs(imag(found)))<1e-10); assert(strcmp(marker,'x'));
print(figure(1),'/private/tmp/problemarium matlab iteration01 final sealed run/plots/xp4/xp4.png','-dpng');
fid=fopen('/private/tmp/problemarium matlab iteration01 final sealed run/plots/xp4/result.json','w');fputs(fid,jsonencode(struct('poles_real',real(expected),'poles_imag',imag(expected),'marker',marker)));fclose(fid);
