import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mysite.mysite.settings")

from django.contrib.auth.models import User
from django.core import mail
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from familytree.models import Branch, Family, Image, Person, Profile


def create_person(display_name):
    """
    Create a person with the given display name
    """
    return Person.objects.create(display_name=display_name)


def create_family(display_name, wife, husband):
    """
    Create a family with the given display name
    """
    return Family.objects.create(display_name=display_name, wife=wife, husband=husband)


def create_image(big_name):
    """
    Create an image with the given name
    """
    return Image.objects.create(big_name=big_name)


def create_branch(display_name):
    """
    Create a branch with the given name
    """
    return Branch.objects.create(display_name=display_name)


def create_profile(user):
    """
    Create a profile for the given user
    """
    return Profile.objects.create(user=user)


class TestDetailViews(TestCase):
    def test_person_detail_view(self):
        """
        Test that person detail view loads
        """
        this_person = create_person(display_name="Marcia Brady")
        response = self.client.get(reverse("person_detail", args=(this_person.id,)))
        self.assertEqual(response.status_code, 302)

    def test_family_detail_view(self):
        """
        Test that family detail view loads
        """
        wife = create_person(display_name="Carol Brady")
        husband = create_person(display_name="Mike Brady")
        this_family = create_family(display_name="The Bradys (Mike & Carol)", wife=wife, husband=husband)
        response = self.client.get(reverse("family_detail", args=(this_family.id,)))
        self.assertEqual(response.status_code, 302)

    def test_image_detail_view(self):
        """
        Test that image detail view loads
        """
        this_image = create_image(big_name="blah.jpg")
        response = self.client.get(reverse("image_detail", args=(this_image.id,)))
        self.assertEqual(response.status_code, 302)


class TestLoggedOutViews(TestCase):
    def test_landing_page(self):
        response = self.client.get(reverse("landing"))
        self.assertEqual(response.status_code, 200)


class TestOtherViews(TestCase):
    def setUp(self):
        create_branch("BRANCH ONE")
        create_branch("BRANCH TWO")
        create_branch("BRANCH THREE")
        create_branch("BRANCH FOUR")

        self.client = Client()
        self.user = User.objects.create_user("john", "lennon@thebeatles.com", "johnpassword")

        self.person = create_person(display_name="Marcia Brady")

        self.profile = Profile()
        self.profile.user = self.user
        self.profile.guest_user = False
        self.profile.person = self.person
        self.profile.save()

        first_branch = Branch.objects.filter(pk=1)
        self.profile.branches.set(first_branch)
        self.profile.save()

    def test_other_views(self):
        """
        Test that index views load
        """

        self.client.login(username="john", password="johnpassword")

        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)

        response = self.client.get(reverse("person_index"))
        self.assertEqual(response.status_code, 200)
        # self.assertContains(response, "No people are available.")

        response = self.client.get(reverse("family_index"))
        self.assertEqual(response.status_code, 200)
        # self.assertContains(response, "No families are available.")

        response = self.client.get(reverse("image_index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No images are available.")

        response = self.client.get(reverse("video_index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No videos are available.")

        response = self.client.get(reverse("outline"))
        self.assertEqual(response.status_code, 200)

        response = self.client.get(reverse("history"))
        self.assertEqual(response.status_code, 200)

        response = self.client.get(reverse("account"))
        self.assertEqual(response.status_code, 200)

        response = self.client.get(reverse("user_metrics"))
        self.assertEqual(response.status_code, 200)


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class TestPersonEditEmail(TestCase):
    def setUp(self):
        branch = create_branch("BRANCH ONE")
        self.user = User.objects.create_user("editor", "editor@example.com", "password")
        self.person = Person.objects.create(
            first="Original",
            last="Person",
            display_name="Original Person",
            birthdate_note="June, 1831",
            notes1="  First line\nSecond line  ",
        )
        profile = Profile.objects.create(user=self.user, person=self.person, guest_user=False)
        profile.branches.add(branch)
        self.client.force_login(self.user)
        mail.outbox.clear()

    def test_email_lists_changed_fields_with_before_and_after_values(self):
        form_response = self.client.get(reverse("edit_person", args=(self.person.id,)))
        self.assertContains(form_response, 'id="birthdate_note" name="birthdate_note"')
        self.assertContains(
            form_response,
            '<textarea class="form-control" id="notes1" name="notes1" rows="3">  First line\nSecond line  </textarea>',
        )

        response = self.client.post(
            reverse("edit_person", args=(self.person.id,)),
            {
                "first": "Updated",
                "nickname": "",
                "middle": "",
                "last": "Person",
                "maiden": "",
                "birthdate": "",
                "birthdate_note": "June, 1831",
                "birthplace": "",
                "education": "",
                "work": "",
                "interests": "",
                "current_location": "",
                "notes1": "  First line\nSecond line  ",
                "notes2": "",
                "notes3": "",
                "deathdate": "1984-05-06",
                "deathdate_note": "",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        self.person.refresh_from_db()
        self.assertEqual(self.person.birthdate_note, "June, 1831")
        self.assertEqual(self.person.notes1, "  First line\nSecond line  ")
        message = mail.outbox[0].body
        self.assertIn("First\n  Before: Original\n  After: Updated", message)
        self.assertIn("Death date\n  Before: (blank)\n  After: May 6, 1984", message)
        self.assertIn("Death date: May 6, 1984", message)
        self.assertNotIn("Last\n  Before:", message)
        self.assertNotIn("Birthdate note\n  Before:", message)
        self.assertNotIn("Notes1\n  Before:", message)


class TestMobileIndexBranchPicker(TestCase):
    def setUp(self):
        self.branches = [create_branch("BRANCH %s" % number) for number in range(1, 5)]
        self.user = User.objects.create_user("john", "lennon@thebeatles.com", "johnpassword")
        self.profile = Profile.objects.create(user=self.user, guest_user=False)
        self.profile.branches.set(self.branches[:1])
        self.client.force_login(self.user)
        self.profile.branches.set(self.branches)

        for branch in self.branches:
            person = Person.objects.create(display_name="Person %s" % branch.id, reviewed=True, hidden=False)
            person.branches.add(branch)
            family = Family.objects.create(
                display_name="Family %s" % branch.id,
                reviewed=True,
                show_on_branch_view=True,
                branch_seq=3,
            )
            family.branches.add(branch)

    def test_mobile_picker_shows_accessible_branches(self):
        self.profile.branches.set(self.branches[:2])

        for index_url in ("person_index", "family_index"):
            response = self.client.get(reverse(index_url) + "?show_mobile=1")
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, "Choose a branch:")
            self.assertEqual(response.content.decode().count("<option value="), 2)
            self.assertEqual(response.content.decode().count("data-index-branch="), 2)

    def test_mobile_picker_supports_four_branches(self):
        response = self.client.get(reverse("family_index") + "?show_mobile=1")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Choose a branch:")
        self.assertEqual(response.content.decode().count("<option value="), 4)
        self.assertEqual(response.content.decode().count("data-index-branch="), 4)

    def test_desktop_index_keeps_all_columns_without_picker(self):
        self.profile.branches.set(self.branches[:2])

        response = self.client.get(reverse("person_index"))

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Choose a branch:")
        self.assertContains(response, "two_branch_display")


class TestImageDetailWithImages(TestCase):
    def setUp(self):
        # basic user/profile setup
        self.client = Client()
        self.user = User.objects.create_user("jane", "jane@example.com", "janepass")
        self.person = create_person(display_name="Test Person")
        self.profile = Profile()
        self.profile.user = self.user
        self.profile.guest_user = False
        self.profile.person = self.person
        self.profile.save()

    def test_image_detail_with_images_param(self):
        # create two images
        img1 = create_image(big_name="one.jpg")
        img2 = create_image(big_name="two.jpg")

        # login
        self.client.login(username="jane", password="janepass")

        # request image detail with images param
        url = reverse("image_detail", args=(img1.id,)) + "?images=%d,%d" % (
            img1.id,
            img2.id,
        )
        response = self.client.get(url)

        # should render the page
        self.assertEqual(response.status_code, 200)

        # context should include ordered images
        images_ctx = response.context.get("images")
        self.assertIsNotNone(images_ctx)
        self.assertEqual(len(images_ctx), 2)
        self.assertEqual(images_ctx[0].id, img1.id)
        self.assertEqual(images_ctx[1].id, img2.id)

        # thumbnails markup should include the image filenames
        content = response.content.decode("utf-8")
        self.assertIn("one.jpg", content)
        self.assertIn("two.jpg", content)


class TestTurboFramePartial(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("jane", "jane@example.com", "janepass")
        self.person = create_person(display_name="Test Person")
        self.profile = Profile.objects.create(user=self.user, person=self.person, guest_user=False)
        self.client = Client()
        self.client.login(username="jane", password="janepass")
        self.image = create_image(big_name="partial.jpg")

    def test_image_detail_partial_turbo_frame(self):
        url = reverse("image_detail", args=(self.image.id,))
        response = self.client.get(url, HTTP_TURBO_FRAME="image-frame")
        self.assertEqual(response.status_code, 200)
        # Should render the partial template, not the full page
        content = response.content.decode("utf-8")
        self.assertIn('<turbo-frame id="image-frame">', content)
        self.assertEqual(content.count('<turbo-frame id="image-frame">'), 1)

    def test_image_detail_page_has_single_turbo_frame(self):
        url = reverse("image_detail", args=(self.image.id,))
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")
        self.assertEqual(content.count('<turbo-frame id="image-frame">'), 1)
        self.assertIn("turbo.es2017-umd.min.js", content)
        self.assertNotIn("turbo-django.js", content)
