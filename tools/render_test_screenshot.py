"""Run Django checks/tests and render the real stdout for report evidence."""

from datetime import datetime
import os
from pathlib import Path
import subprocess
import textwrap

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
PYTHON = ROOT / '.venv' / 'Scripts' / 'python.exe'
OUTPUT = ROOT / 'report' / 'figures' / 'test_terminal.png'
LOG = ROOT / 'report' / 'test_output.txt'


def run(arguments):
    completed = subprocess.run(
        [str(PYTHON), *arguments],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    output = (completed.stdout + completed.stderr).strip()
    if completed.returncode != 0:
        raise RuntimeError(output)
    return output


def render(commands):
    lines = []
    for label, output in commands:
        lines.append(('command', f'PS Django_Blog> .venv\\Scripts\\python.exe {label}'))
        for line in output.splitlines():
            kind = 'success' if line.startswith(('OK', 'System check', 'superuser=')) else 'normal'
            wrapped = textwrap.wrap(line, width=112) or ['']
            lines.extend((kind, part) for part in wrapped)
        lines.append(('normal', ''))
    lines.append(('success', f'All evidence commands exited 0 at {datetime.now():%Y-%m-%d %H:%M:%S}'))

    width = 1600
    line_height = 27
    top = 82
    bottom = 44
    image = Image.new('RGB', (width, top + line_height * len(lines) + bottom), '#0C0C0C')
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, width, 48), fill='#202020')
    draw.ellipse((18, 15, 36, 33), fill='#FF5F56')
    draw.ellipse((46, 15, 64, 33), fill='#FFBD2E')
    draw.ellipse((74, 15, 92, 33), fill='#27C93F')
    font = ImageFont.truetype('C:/Windows/Fonts/consola.ttf', 20)
    title_font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 18)
    draw.text((width / 2 - 140, 13), 'PowerShell - Django_Blog', fill='#D1D5DB', font=title_font)
    colors = {'command': '#7DD3FC', 'success': '#4ADE80', 'normal': '#E5E7EB'}
    for index, (kind, line) in enumerate(lines):
        draw.text((22, top + index * line_height), line, fill=colors[kind], font=font)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    image.save(OUTPUT)
    LOG.write_text(
        '\n\n'.join(f'$ {label}\n{output}' for label, output in commands),
        encoding='utf-8',
    )
    print(OUTPUT)


def main():
    summary = (
        "from django.contrib.auth import get_user_model; "
        "from blogs.models import BlogPost; "
        "U=get_user_model(); "
        "print('superuser=', [(u.username,u.is_superuser) for u in U.objects.filter(is_superuser=True)]); "
        "print('users=', list(U.objects.order_by('username').values_list('username', flat=True))); "
        "print('posts=', [(p.title,p.owner.username,str(p.date_added)) for p in BlogPost.objects.select_related('owner').order_by('date_added')])"
    )
    commands = [
        ('manage.py check', run(['manage.py', 'check'])),
        ('manage.py test blogs -v 1', run(['manage.py', 'test', 'blogs', '-v', '1'])),
        ('manage.py shell -c "...">', run(['manage.py', 'shell', '-c', summary])),
    ]
    render(commands)


if __name__ == '__main__':
    main()
