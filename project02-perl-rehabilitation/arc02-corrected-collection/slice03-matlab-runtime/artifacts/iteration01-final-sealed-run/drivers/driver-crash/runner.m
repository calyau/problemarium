cd('/private/tmp/problemarium matlab iteration01 final sealed run/drivers/driver-crash');
graphics_toolkit('gnuplot'); set(0,'defaultfigurevisible','off'); pause('off');
run('/private/tmp/problemarium matlab iteration01 final sealed run/drivers/driver-crash/crashworthinesssol.m');
assert(abs(t(1))<1e-14 && abs(t(end)-T)<1e-12 && rows(X)==numel(t) && columns(X)==2); assert(all(isfinite(X(:))) && norm(X(end,:)-X(1,:))>0);
global m k b; sigma=b/(2*m); wd=sqrt(k/m-sigma^2); xe=exp(-sigma*t).*(0*cos(wd*t)+(4.470/wd)*sin(wd*t)); ve=exp(-sigma*t).*(4.470*cos(wd*t)-(sigma*4.470/wd)*sin(wd*t)); err=max(abs(X-[xe,ve]),[],1); assert(err(1)<5e-4 && err(2)<1e-2);
figs=findall(0,'type','figure'); for j=1:numel(figs); graphics_toolkit(figs(j),'gnuplot'); print(figs(j),sprintf('plot-%02d.png',j),'-dpng'); end;
if exist('X','var'); state=X; else; state=v; end; if exist('err','var'); max_error=err; elseif exist('expected','var'); max_error=max(abs(state-expected)); else; max_error=[]; end; fid=fopen('/private/tmp/problemarium matlab iteration01 final sealed run/drivers/driver-crash/result.json','w'); fputs(fid,jsonencode(struct('t',t,'state',state,'max_error',max_error,'figure_count',numel(figs)))); fclose(fid);
