from datetime import timedelta

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import BlogPost


User = get_user_model()


class BlogPostModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username='writer',
            password='test-password-123',
        )
        cls.post = BlogPost.objects.create(
            title='First note',
            text='A short post.',
            owner=cls.user,
        )

    def test_model_text_and_url(self):
        self.assertEqual(str(self.post), 'First note')
        self.assertEqual(
            self.post.get_absolute_url(),
            reverse('blogs:post_detail', args=[self.post.pk]),
        )

    def test_model_is_registered_in_admin(self):
        self.assertTrue(admin.site.is_registered(BlogPost))


class BlogPageAndPermissionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.alice = User.objects.create_user(
            username='alice',
            password='alice-demo-password',
        )
        cls.bob = User.objects.create_user(
            username='bob',
            password='bob-demo-password',
        )
        now = timezone.now()
        cls.older = BlogPost.objects.create(
            title='Older public post',
            text='This older post is public.',
            owner=cls.alice,
        )
        cls.newer = BlogPost.objects.create(
            title='Newer public post',
            text='This newer post is also public.',
            owner=cls.bob,
        )
        BlogPost.objects.filter(pk=cls.older.pk).update(
            date_added=now - timedelta(days=2)
        )
        BlogPost.objects.filter(pk=cls.newer.pk).update(
            date_added=now - timedelta(days=1)
        )

    def test_home_is_public_and_chronological(self):
        response = self.client.get(reverse('blogs:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Older public post')
        self.assertContains(response, 'Newer public post')
        self.assertEqual(
            list(response.context['posts']),
            [self.older, self.newer],
        )

    def test_post_detail_is_public(self):
        response = self.client.get(self.older.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'This older post is public.')
        self.assertContains(response, '@alice')

    def test_anonymous_users_cannot_create_or_edit(self):
        new_response = self.client.get(reverse('blogs:new_post'))
        edit_response = self.client.get(
            reverse('blogs:edit_post', args=[self.older.pk])
        )
        self.assertEqual(new_response.status_code, 302)
        self.assertIn(reverse('login'), new_response.url)
        self.assertEqual(edit_response.status_code, 302)
        self.assertIn(reverse('login'), edit_response.url)

    def test_authenticated_user_can_create_owned_post(self):
        self.client.force_login(self.alice)
        response = self.client.post(
            reverse('blogs:new_post'),
            {'title': 'Created through form', 'text': 'Form content.'},
        )
        created = BlogPost.objects.get(title='Created through form')
        self.assertEqual(created.owner, self.alice)
        self.assertEqual(created.text, 'Form content.')
        self.assertRedirects(response, created.get_absolute_url())

    def test_blank_form_is_not_saved(self):
        self.client.force_login(self.alice)
        response = self.client.post(
            reverse('blogs:new_post'),
            {'title': '', 'text': ''},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(BlogPost.objects.count(), 2)
        self.assertTrue(response.context['form'].errors)

    def test_owner_can_edit_post(self):
        self.client.force_login(self.alice)
        response = self.client.post(
            reverse('blogs:edit_post', args=[self.older.pk]),
            {'title': 'Updated by Alice', 'text': 'Updated body.'},
        )
        self.older.refresh_from_db()
        self.assertEqual(self.older.title, 'Updated by Alice')
        self.assertEqual(self.older.text, 'Updated body.')
        self.assertEqual(self.older.owner, self.alice)
        self.assertRedirects(response, self.older.get_absolute_url())

    def test_other_user_cannot_edit_or_submit_owner_form(self):
        self.client.force_login(self.bob)
        edit_url = reverse('blogs:edit_post', args=[self.older.pk])
        get_response = self.client.get(edit_url)
        post_response = self.client.post(
            edit_url,
            {'title': 'Unauthorized change', 'text': 'Should not save.'},
        )
        self.older.refresh_from_db()
        self.assertEqual(get_response.status_code, 404)
        self.assertEqual(post_response.status_code, 404)
        self.assertEqual(self.older.title, 'Older public post')
        self.assertEqual(self.older.text, 'This older post is public.')

    def test_owner_sees_edit_link_but_other_user_does_not(self):
        self.client.force_login(self.alice)
        owner_page = self.client.get(reverse('blogs:home'))
        self.assertContains(
            owner_page,
            reverse('blogs:edit_post', args=[self.older.pk]),
        )
        self.assertNotContains(
            owner_page,
            reverse('blogs:edit_post', args=[self.newer.pk]),
        )


class BlogAuthenticationAndAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='admin-demo-password',
        )
        cls.post = BlogPost.objects.create(
            title='Visible in Django admin',
            text='The changelist should show this post.',
            owner=cls.admin,
        )

    def test_login_page_renders(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Log in')

    def test_superuser_can_open_post_admin_changelist(self):
        self.assertTrue(
            self.client.login(
                username='admin',
                password='admin-demo-password',
            )
        )
        response = self.client.get(
            reverse('admin:blogs_blogpost_changelist')
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Visible in Django admin')
        self.assertContains(response, 'admin')

    def test_superuser_can_open_add_post_form(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse('admin:blogs_blogpost_add'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Title')
        self.assertContains(response, 'Owner')
