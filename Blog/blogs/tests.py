"""Automated tests covering the Project 3 assignment requirements."""
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .forms import EditPostForm, NewPostForm
from .models import BlogPost

User = get_user_model()


class BlogPostModelTests(TestCase):
    def test_required_fields_exist(self):
        field_names = {f.name for f in BlogPost._meta.get_fields()}
        self.assertTrue({"title", "text", "date_added", "owner"}.issubset(field_names))

    def test_default_ordering_is_newest_first(self):
        mina = User.objects.create_user(username="mina", password="blog123456")
        old = BlogPost.objects.create(title="Old", text="...", owner=mina)
        new = BlogPost.objects.create(title="New", text="...", owner=mina)
        self.assertEqual(list(BlogPost.objects.all()), [new, old])
        self.assertIsNotNone(old.date_added)

    def test_form_exposes_content_fields_but_not_owner(self):
        # Two separate forms share the content-field whitelist; owner/date_added/views stay server-set.
        self.assertIsNot(NewPostForm, EditPostForm)
        for form_cls in (NewPostForm, EditPostForm):
            self.assertEqual(
                list(form_cls.Meta.fields),
                ["title", "category", "summary", "cover", "text"],
            )


class PublicHomepageTests(TestCase):
    def setUp(self):
        self.mina = User.objects.create_user(username="mina", password="blog123456")
        self.post = BlogPost.objects.create(
            title="第一篇", text="完整正文内容", owner=self.mina
        )

    def test_homepage_is_public_and_shows_intro_and_dated_posts(self):
        response = self.client.get(reverse("blogs:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "你好，我是")
        self.assertContains(response, "Dawn")
        self.assertContains(response, self.post.title)
        self.assertContains(response, self.post.date_added.strftime("%Y-%m-%d"))

    def test_full_text_is_readable_without_signing_in(self):
        response = self.client.get(
            reverse("blogs:post_detail", kwargs={"pk": self.post.pk})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "完整正文内容")


class GuestAccessTests(TestCase):
    def setUp(self):
        self.mina = User.objects.create_user(username="mina", password="blog123456")
        self.post = BlogPost.objects.create(title="第一篇", text="正文", owner=self.mina)

    def test_guest_cannot_open_new_post_form(self):
        response = self.client.get(reverse("blogs:new_post"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("blogs:login"), response["Location"])

    def test_guest_cannot_submit_new_post(self):
        count = BlogPost.objects.count()
        response = self.client.post(
            reverse("blogs:new_post"), {"title": "hack", "text": "hack"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(BlogPost.objects.count(), count)

    def test_guest_cannot_edit_post(self):
        response = self.client.get(
            reverse("blogs:edit_post", kwargs={"pk": self.post.pk})
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("blogs:login"), response["Location"])

    def test_guest_cannot_delete_post(self):
        response = self.client.post(
            reverse("blogs:delete_post", kwargs={"pk": self.post.pk})
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(BlogPost.objects.filter(pk=self.post.pk).exists())


class AuthorWorkflowTests(TestCase):
    def setUp(self):
        self.mina = User.objects.create_user(username="mina", password="blog123456")
        self.kai = User.objects.create_user(username="kai", password="blog123456")
        self.client.force_login(self.mina)

    def test_new_post_sets_owner_to_signed_in_user_and_persists(self):
        response = self.client.post(
            reverse("blogs:new_post"), {"title": "新文章", "text": "新正文"}
        )
        post = BlogPost.objects.get(title="新文章")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(post.owner, self.mina)
        self.assertEqual(post.text, "新正文")
        # Simulate a reload: the record and its owner are still there
        self.assertTrue(
            BlogPost.objects.filter(pk=post.pk, owner=self.mina).exists()
        )

    def test_edit_post_preloads_existing_values(self):
        post = BlogPost.objects.create(title="原标题", text="原正文", owner=self.mina)
        response = self.client.get(
            reverse("blogs:edit_post", kwargs={"pk": post.pk})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "原标题")
        self.assertContains(response, "原正文")

    def test_author_edit_updates_same_post_and_keeps_owner(self):
        post = BlogPost.objects.create(title="原标题", text="原正文", owner=self.mina)
        original_pk = post.pk
        original_date = post.date_added
        response = self.client.post(
            reverse("blogs:edit_post", kwargs={"pk": post.pk}),
            {"title": "新标题", "text": "新正文"},
        )
        post.refresh_from_db()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(post.pk, original_pk)
        self.assertEqual(BlogPost.objects.count(), 1)
        self.assertEqual(post.title, "新标题")
        self.assertEqual(post.text, "新正文")
        self.assertEqual(post.owner, self.mina)
        self.assertEqual(post.date_added, original_date)


class OwnerPermissionTests(TestCase):
    def setUp(self):
        self.mina = User.objects.create_user(username="mina", password="blog123456")
        self.kai = User.objects.create_user(username="kai", password="blog123456")
        self.post = BlogPost.objects.create(
            title="Mina 的文章", text="原文", owner=self.mina
        )
        self.client.force_login(self.kai)

    def test_other_user_cannot_open_edit_form(self):
        response = self.client.get(
            reverse("blogs:edit_post", kwargs={"pk": self.post.pk})
        )
        self.assertEqual(response.status_code, 403)

    def test_other_user_cannot_submit_edit(self):
        response = self.client.post(
            reverse("blogs:edit_post", kwargs={"pk": self.post.pk}),
            {"title": "被篡改", "text": "bad"},
        )
        self.post.refresh_from_db()
        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.post.title, "Mina 的文章")
        self.assertEqual(self.post.text, "原文")

    def test_other_user_cannot_delete_post(self):
        response = self.client.post(
            reverse("blogs:delete_post", kwargs={"pk": self.post.pk})
        )
        self.assertEqual(response.status_code, 403)
        self.assertTrue(BlogPost.objects.filter(pk=self.post.pk).exists())


class AdminAccessTests(TestCase):
    def test_superuser_can_open_admin(self):
        admin_user = User.objects.create_superuser(
            username="boss", email="boss@example.com", password="blog123456"
        )
        self.client.force_login(admin_user)
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 200)

    def test_regular_user_cannot_open_admin(self):
        kai = User.objects.create_user(username="kai", password="blog123456")
        self.client.force_login(kai)
        response = self.client.get(reverse("admin:index"))
        self.assertEqual(response.status_code, 302)
