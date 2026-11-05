cd('/private/tmp/problemarium matlab iteration01 final sealed run/drivers/driver-blocked');
graphics_toolkit('gnuplot'); set(0,'defaultfigurevisible','off'); pause('off');
run('/private/tmp/problemarium matlab iteration01 final sealed run/drivers/driver-blocked/blockedspringssol.m');
assert(abs(t(1))<1e-14 && abs(t(end)-T)<1e-12 && rows(X)==numel(t) && columns(X)==2); assert(all(isfinite(X(:))) && norm(X(end,:)-X(1,:))>0);
global m k b fa; sigma=b/(2*m); wd=sqrt(k/m-sigma^2); xe=fa/k*(1-exp(-sigma*t).*(cos(wd*t)+sigma/wd*sin(wd*t))); ve=fa/(m*wd)*exp(-sigma*t).*sin(wd*t); err=max(abs(X-[xe,ve]),[],1); assert(err(1)<1e-6 && err(2)<3e-5);
figs=findall(0,'type','figure'); for j=1:numel(figs); graphics_toolkit(figs(j),'gnuplot'); print(figs(j),sprintf('plot-%02d.png',j),'-dpng'); end;
if exist('X','var'); state=X; else; state=v; end; if exist('err','var'); max_error=err; elseif exist('expected','var'); max_error=max(abs(state-expected)); else; max_error=[]; end; fid=fopen('/private/tmp/problemarium matlab iteration01 final sealed run/drivers/driver-blocked/result.json','w'); fputs(fid,jsonencode(struct('t',t,'state',state,'max_error',max_error,'figure_count',numel(figs)))); fclose(fid);
