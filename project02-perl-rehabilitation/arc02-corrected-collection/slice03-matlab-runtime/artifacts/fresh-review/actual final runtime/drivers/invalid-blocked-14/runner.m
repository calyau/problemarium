addpath('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice03-matlab-runtime/artifacts/fresh-review/actual final runtime/drivers/invalid-blocked-14/spy','-begin');
cd('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice03-matlab-runtime/artifacts/fresh-review/actual final runtime/drivers/invalid-blocked-14');
graphics_toolkit('gnuplot'); set(0,'defaultfigurevisible','off'); pause('off');
try;
run('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice03-matlab-runtime/artifacts/fresh-review/actual final runtime/drivers/invalid-blocked-14/blockedspringssol.m');
catch err; caught=err.identifier; msg=err.message; end;
if ~exist('caught','var') || ~strcmp(caught,'Problemarium:InvalidDuration'); error('Harness:WrongRejection','wrong error id/message'); end;
if exist('ode45-called','file'); error('Harness:IntegratedBeforeReject','ode45 called before reject'); end;
fid=fopen('/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc02-corrected-collection/slice03-matlab-runtime/artifacts/fresh-review/actual final runtime/drivers/invalid-blocked-14/result.json','w');fputs(fid,jsonencode(struct('rejected',true,'identifier',caught,'message',msg)));fclose(fid);
