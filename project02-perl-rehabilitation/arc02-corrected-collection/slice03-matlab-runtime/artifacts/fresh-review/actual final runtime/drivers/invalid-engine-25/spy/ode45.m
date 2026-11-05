function varargout=ode45(varargin)
fid=fopen('ode45-called','w');fputs(fid,'called');fclose(fid);
error('Problemarium:UnexpectedOde45','ode45 spy was reached');
end
