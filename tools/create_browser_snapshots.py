"""Save authenticated Django pages for reproducible headless-browser screenshots."""

import os
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Blog.settings')

import django

django.setup()

from django.contrib.auth import get_user_model
from django.test import Client


FIGURES = ROOT / 'report' / 'figures'
BASE = '<base href="http://127.0.0.1:8765/">'


def save_snapshot(client, url, filename):
    response = client.get(url)
    if response.status_code != 200:
        raise RuntimeError(f'{url} returned {response.status_code}')
    html = response.content.decode('utf-8')
    html = html.replace('<head>', f'<head>{BASE}', 1)
    (FIGURES / filename).write_text(html, encoding='utf-8')
    print(filename, response.status_code, len(html))


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    client = Client()
    assert client.login(username='admin', password='BlogDemo2026!')
    save_snapshot(
        client,
        '/admin/blogs/blogpost/',
        'admin_posts.html',
    )

    User = get_user_model()
    alice = User.objects.get(username='alice')
    client.force_login(alice)
    save_snapshot(client, '/posts/new/', 'new_post_form.html')


if __name__ == '__main__':
    main()
