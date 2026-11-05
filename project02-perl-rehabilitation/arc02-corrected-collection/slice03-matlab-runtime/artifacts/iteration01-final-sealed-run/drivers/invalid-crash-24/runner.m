addpath('/private/tmp/problemarium matlab iteration01 final sealed run/drivers/invalid-crash-24/spy','-begin');
cd('/private/tmp/problemarium matlab iteration01 final sealed run/drivers/invalid-crash-24');
graphics_toolkit('gnuplot'); set(0,'defaultfigurevisible','off'); pause('off');
try;
run('/private/tmp/problemarium matlab iteration01 final sealed run/drivers/invalid-crash-24/crashworthinesssol.m');
catch err; caught=err.identifier; msg=err.message; end;
if ~exist('caught','var') || ~strcmp(caught,'Problemarium:InvalidDuration'); error('Harness:WrongRejection','wrong error id/message'); end;
if exist('ode45-called','file'); error('Harness:IntegratedBeforeReject','ode45 called before reject'); end;
fid=fopen('/private/tmp/problemarium matlab iteration01 final sealed run/drivers/invalid-crash-24/result.json','w');fputs(fid,jsonencode(struct('rejected',true,'identifier',caught,'message',msg)));fclose(fid);
