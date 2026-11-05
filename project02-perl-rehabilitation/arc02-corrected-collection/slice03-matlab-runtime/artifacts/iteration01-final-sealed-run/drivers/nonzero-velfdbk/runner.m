cd('/private/tmp/problemarium matlab iteration01 final sealed run/drivers/nonzero-velfdbk');
graphics_toolkit('gnuplot'); set(0,'defaultfigurevisible','off'); pause('off');
run('/private/tmp/problemarium matlab iteration01 final sealed run/drivers/nonzero-velfdbk/velfdbksol.m');
expected=10+(0.4-10).*exp(-((0.5+1.5)/2).*(t-1)); assert(numel(t)==3 && max(abs(t-[1;1.5;2]))<1e-12); assert(max(abs(v-expected))<1e-4);
figs=findall(0,'type','figure'); for j=1:numel(figs); graphics_toolkit(figs(j),'gnuplot'); print(figs(j),sprintf('plot-%02d.png',j),'-dpng'); end;
if exist('X','var'); state=X; else; state=v; end; if exist('err','var'); max_error=err; elseif exist('expected','var'); max_error=max(abs(state-expected)); else; max_error=[]; end; fid=fopen('/private/tmp/problemarium matlab iteration01 final sealed run/drivers/nonzero-velfdbk/result.json','w'); fputs(fid,jsonencode(struct('t',t,'state',state,'max_error',max_error,'figure_count',numel(figs)))); fclose(fid);
