inputs=jsondecode(fileread('/private/tmp/problemarium fresh phase B 6926593 6lay5znw/independent parse output/inputs.json'));
rows=struct('path',{},'ok',{},'identifier',{},'message',{});
for k=1:numel(inputs)
 try
  __parse_file__(inputs(k).scratch,false);
  rows(k)=struct('path',inputs(k).path,'ok',true,'identifier','','message','');
 catch err
  rows(k)=struct('path',inputs(k).path,'ok',false,'identifier',err.identifier,'message',err.message);
 end
end
fid=fopen('/private/tmp/problemarium fresh phase B 6926593 6lay5znw/independent parse output/results.json','w');fputs(fid,jsonencode(rows));fclose(fid);
fprintf('ACTUAL_OCTAVE=%s\n',version);
