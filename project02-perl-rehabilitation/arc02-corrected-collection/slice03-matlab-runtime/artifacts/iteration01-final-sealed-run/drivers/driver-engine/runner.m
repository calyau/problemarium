cd('/private/tmp/problemarium matlab iteration01 final sealed run/drivers/driver-engine');
graphics_toolkit('gnuplot'); set(0,'defaultfigurevisible','off'); pause('off');
run('/private/tmp/problemarium matlab iteration01 final sealed run/drivers/driver-engine/engstartsol.m');
assert(abs(t(1))<1e-14 && abs(t(end)-T)<1e-12 && rows(X)==numel(t) && columns(X)==2); assert(all(isfinite(X(:))) && norm(X(end,:)-X(1,:))>0);
global m k b fa Om; sigma=b/(2*m); wd=sqrt(k/m-sigma^2); D=k-m*Om^2; E=b*Om; A=fa*D/(D^2+E^2); B=-fa*E/(D^2+E^2); C=-B; S=(sigma*C-A*Om)/wd; xe=A*sin(Om*t)+B*cos(Om*t)+exp(-sigma*t).*(C*cos(wd*t)+S*sin(wd*t)); ve=A*Om*cos(Om*t)-B*Om*sin(Om*t)+exp(-sigma*t).*((-sigma*C+wd*S).*cos(wd*t)+(-sigma*S-wd*C).*sin(wd*t)); err=max(abs(X-[xe,ve]),[],1); assert(err(1)<5e-7 && err(2)<5e-5);
figs=findall(0,'type','figure'); for j=1:numel(figs); graphics_toolkit(figs(j),'gnuplot'); print(figs(j),sprintf('plot-%02d.png',j),'-dpng'); end;
if exist('X','var'); state=X; else; state=v; end; if exist('err','var'); max_error=err; elseif exist('expected','var'); max_error=max(abs(state-expected)); else; max_error=[]; end; fid=fopen('/private/tmp/problemarium matlab iteration01 final sealed run/drivers/driver-engine/result.json','w'); fputs(fid,jsonencode(struct('t',t,'state',state,'max_error',max_error,'figure_count',numel(figs)))); fclose(fid);
