"""Create reproducible demo users, a superuser, and chronological posts."""

from datetime import datetime

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from blogs.models import BlogPost


class Command(BaseCommand):
    help = 'Create demo users, the admin superuser, and three sample posts.'

    def handle(self, *args, **options):
        User = get_user_model()
        password = 'BlogDemo2026!'

        admin, _ = User.objects.get_or_create(
            username='admin',
            defaults={'email': 'admin@example.com'},
        )
        admin.email = 'admin@example.com'
        admin.is_staff = True
        admin.is_superuser = True
        admin.set_password(password)
        admin.save()

        authors = {}
        for username in ('alice', 'bob'):
            user, _ = User.objects.get_or_create(
                username=username,
                defaults={'email': f'{username}@example.com'},
            )
            user.email = f'{username}@example.com'
            user.set_password(password)
            user.save()
            authors[username] = user

        zone = timezone.get_current_timezone()
        samples = (
            (
                admin,
                'Welcome to the Blog',
                'This blog uses Django models, forms, authentication, and ownership checks. Reading is open to everyone.',
                datetime(2026, 12, 20, 9, 0, tzinfo=zone),
            ),
            (
                authors['alice'],
                'Building Forms with Django',
                'A ModelForm handles validation for new posts and edits. The view assigns the signed-in user as the owner.',
                datetime(2026, 12, 21, 14, 30, tzinfo=zone),
            ),
            (
                authors['bob'],
                'Why Ownership Checks Matter',
                'The edit view filters by both post ID and requested user. Another account receives a 404 before any form is processed.',
                datetime(2026, 12, 22, 10, 15, tzinfo=zone),
            ),
        )
        for owner, title, text, added in samples:
            post, _ = BlogPost.objects.update_or_create(
                owner=owner,
                title=title,
                defaults={'text': text},
            )
            BlogPost.objects.filter(pk=post.pk).update(date_added=added)

        self.stdout.write(
            self.style.SUCCESS(
                'Demo data ready: superuser=admin, users=alice/bob, '
                'password=BlogDemo2026!, posts=3'
            )
        )
