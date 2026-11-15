% Regenerate the "Theta" angles of Additional file 2 ("Raw Data") of
% Chen et al., "Caenorhabditis elegans exhibits positive gravitaxis", BMC Biology 19 (2021),
% https://doi.org/10.1186/s12915-021-01119-9.   Runs in MATLAB and in GNU Octave.
%
% MATLAB's default generator (a fresh session, or rng('default')) is the Mersenne Twister seeded
% with 5489. Octave has no rng('default'), so the same Mersenne Twister state is loaded from
% mt19937_seed5489_state.txt (624 state words plus the position word, as Octave expects); the first
% two draws are then 0.8147 and 0.9058, MATLAB's well-known first values.

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
u = rand(1275, 1);            % one stream; every block below takes positions from it
ang_u   = 180 * u;            % angle = 180*rand
ang_inv = 180 - 180 * u;      % angle = 180 - 180*rand  (two columns of Fig. S20 (A))

% block, sheet, column, first row, last row, stream position (0-based) of the first row, map
B = {
  '3b1',        'Fig. 3b1',     'B',   3, 764,    0, 'u';
  'S11',        'Fig. S11',     'B',   3, 764,    0, 'u';
  '3b2-a',      'Fig.3b2',      'B',   3, 255,  762, 'u';
  '3b2-b',      'Fig.3b2',      'B', 257, 516, 1015, 'u';
  'S13',        'Fig. S13',     'B',   3, 128,    0, 'u';
  'S14',        'Fig. S14',     'B',   3, 128,  252, 'u';
  'S20-dop-2',  'Fig. S20 (A)', 'G',   3, 127,    0, 'inv';
  'S20-n4547',  'Fig. S20 (A)', 'V',   3, 129,  250, 'inv';
  'S25A-4mm-a', 'Fig. S25 (A)', 'B',   3, 122,    0, 'u';
  'S25A-4mm-b', 'Fig. S25 (A)', 'B', 123, 127,  376, 'u';
  'S25A-12mm',  'Fig. S25 (A)', 'B', 128, 261,  242, 'u';
  'S29-420',    'Fig. S29',     'B',   3,  33,  677, 'u';
  'S29-440',    'Fig. S29',     'B',  34,  57,  652, 'u';
  'S29-460',    'Fig. S29',     'B',  58,  87,  709, 'u'};
% plus one cell holding the unrounded draw: Fig.3b2 B256 = 180*u(1015), compared to 1e-9.

% published values: keys "sheet|cell" and the Theta text (the CSV has no quoted fields)
fid = fopen('additional_file_2_theta.csv', 'r');
C = textscan(fid, '%s %s %*s %*s %*s %*s %s %*s %*s', 'Delimiter', ',', 'HeaderLines', 1);
fclose(fid);
keys = strcat(C{1}, '|', C{2});
theta = str2double(C{3});

n_ok = 0; n_all = 0;
for b = 1:size(B, 1)
  rows = (B{b,4}:B{b,5})';
  want = strcat(B{b,2}, '|', B{b,3}, strtrim(cellstr(num2str(rows))));
  [tf, loc] = ismember(want, keys);
  k = B{b,6} + (1:numel(rows))';           % MATLAB index = position + 1
  if strcmp(B{b,7}, 'u'), g = ang_u(k); else, g = ang_inv(k); end
  ok_b = sum(tf & abs(round(10*g)/10 - theta(max(loc, 1))) < 1e-9);
  n_ok = n_ok + ok_b; n_all = n_all + numel(rows);
  printf('%-12s %d of %d cells reproduced\n', B{b,1}, ok_b, numel(rows));
end
[tf, loc] = ismember('Fig.3b2|B256', keys);
p = theta(loc);
ok1 = abs(ang_u(1016) - p) < 1e-9;
n_ok = n_ok + ok1; n_all = n_all + 1;
printf('%-12s %d of 1 cells reproduced\n', '3b2-unrounded', ok1);
printf('\n%d of %d published cells reproduced in MATLAB/Octave.\n', n_ok, n_all);
