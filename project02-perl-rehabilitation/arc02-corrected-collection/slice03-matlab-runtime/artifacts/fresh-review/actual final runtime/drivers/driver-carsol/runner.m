cd('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice03-matlab-runtime/artifacts/fresh-review/actual final runtime/drivers/driver-carsol');
graphics_toolkit('gnuplot'); set(0,'defaultfigurevisible','off'); pause('off');
global g alpha b m; g=9.81; m=999;
run('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice03-matlab-runtime/artifacts/fresh-review/actual final runtime/drivers/driver-carsol/carsol.m');
global g alpha b m; assert(m==2);
expected=(9.81*sin(10*pi/180)/(0.4/2))*(1-exp(-(0.4/2).*t)); assert(numel(t)==5 && max(abs(t-[0;.5;1;1.5;2]))<1e-12); assert(max(abs(v-expected))<1e-6);
figs=findall(0,'type','figure'); for j=1:numel(figs); graphics_toolkit(figs(j),'gnuplot'); print(figs(j),sprintf('plot-%02d.png',j),'-dpng'); end;
if exist('X','var'); state=X; else; state=v; end; if exist('err','var'); max_error=err; elseif exist('expected','var'); max_error=max(abs(state-expected)); else; max_error=[]; end; fid=fopen('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice03-matlab-runtime/artifacts/fresh-review/actual final runtime/drivers/driver-carsol/result.json','w'); fputs(fid,jsonencode(struct('t',t,'state',state,'max_error',max_error,'figure_count',numel(figs)))); fclose(fid);
