"""Render final_report.pdf into web/ (page images + index.html with a clickable contents list) and print the file list."""
import subprocess, re, os, json, time, glob, shutil, html
os.chdir(os.path.dirname(os.path.abspath(__file__)))
T = 'v' + time.strftime('%H%M%S')
for f in glob.glob('web/pages/*.jpg'): os.remove(f)
subprocess.run(['pdftoppm', '-r', '110', '-jpeg', 'final_report.pdf', f'web/pages/{T}'], check=True)
N = len(glob.glob('web/pages/*.jpg'))
shutil.copy('final_report.pdf', 'web/final_report.pdf')
toc = subprocess.run(['pdftotext', '-layout', '-f', '1', '-l', '1', 'final_report.pdf', '-'], capture_output=True, text=True).stdout
toc = toc[toc.index('Contents'):]
items = []
for l in toc.splitlines():
    m = re.match(r'^(\s*)(\d+(?:\.\d+)?)\s+(.*?)[\s.]*?(\d+)\s*$', l)
    if m: items.append((m.group(2), re.sub(r'(\s*\.)+\s*$', '', m.group(3)).strip(), int(m.group(4))))
nav = ''.join(f'<li class="{"sub" if "." in n else "top"}"><a href="#p{p}">{n} {html.escape(t)}</a><span>{p}</span></li>\n' for n, t, p in items)
s = open('web/index.html').read()
figs = ''.join(f'<figure id="p{i}"><img src="pages/{T}-{i:02d}.jpg" alt="Page {i}" loading="lazy"><figcaption>{i} / {N}</figcaption></figure>\n'
               for i in range(1, N + 1))
body = ('<nav aria-label="Contents"><h2>Contents</h2><ol>\n' + nav + '</ol>'
        '<p><a href="final_report.pdf">PDF version</a></p></nav>\n' + figs)
s = re.sub(r'<main>.*</main>', '<main>\n' + body + '</main>', s, flags=re.S)
s = re.sub(r'Draft, \d+ pages', f'Draft, {N} pages', s)
css = ('nav{background:light-dark(#fff,#26272a);box-shadow:0 2px 10px rgba(0,0,0,.18);padding:12px 20px;margin:0 0 20px}'
       'nav h2{font-size:18px;margin:0 0 6px}nav ol{list-style:none;margin:0;padding:0}'
       'nav li{display:flex;justify-content:space-between;gap:12px;padding:2px 0}nav li.sub{padding-left:24px}'
       'nav li.top{font-weight:600}nav a{color:inherit}nav span{opacity:.6}figure{scroll-margin-top:8px}')
s = re.sub(r'/\*NAVCSS\*/.*?/\*END\*/', '', s, flags=re.S).replace('</style>', '/*NAVCSS*/' + css + '/*END*/</style>', 1)
open('web/index.html', 'w').write(s)
files = [{'as': 'index.html', 'path': os.path.abspath('web/index.html')}, {'as': 'final_report.pdf', 'path': os.path.abspath('web/final_report.pdf')}]
files += [{'as': 'pages/' + f, 'path': os.path.abspath('web/pages/' + f)} for f in sorted(os.listdir('web/pages'))]
print(len(items), 'toc entries'); print(json.dumps(files))
