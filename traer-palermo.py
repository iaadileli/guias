"""Copia la guía de ../palermo aquí, con su dirección, su prefijo de caché y el enlace a la portada."""
import re, subprocess, pathlib
aqui = pathlib.Path(__file__).parent; dest = aqui / 'palermo'
OTRAS = '''  <a class="otras-guias" href="../index.html" style="position:absolute;top:14px;left:14px;z-index:2;background:rgba(0,0,0,.45);color:#fff;text-decoration:none;font:600 .85rem/1 -apple-system,'Segoe UI',sans-serif;padding:11px 14px;border-radius:999px">‹ Todas las guías</a>'''
subprocess.run(['rsync', '-a', '--delete'] + ['--exclude=' + x for x in ('.git', '.gitignore', 'node_modules', '.venv', '__pycache__', 'cand', 'hojas', 'mini', 'capturas', 'teselas', '*.log', '.nojekyll', '.DS_Store')]
               + [str(aqui.parent / 'palermo') + '/', str(dest) + '/'], check=True)
for f in ('index.html', 'sw.js'):
    s = (dest / f).read_text()
    s = s.replace('iaadileli.github.io/palermo/', 'iaadileli.github.io/guias/palermo/')
    s = re.sub(r"(['\"])palermo-(?=v\d|['\"])", r'\1guias-palermo-', s)
    if f == 'index.html':
        assert s.count('<header class="hero">') == 1
        s = s.replace('<header class="hero">', '<header class="hero">\n' + OTRAS)
    (dest / f).write_text(s)
