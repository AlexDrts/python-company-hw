from django.test import SimpleTestCase
from django.urls import reverse

from .storage import USERS, create_user


class AccountsTests(SimpleTestCase):
    def setUp(self):
        USERS.clear()

    def tearDown(self):
        USERS.clear()

    def register(self, **overrides):
        data = {
            'username': 'alex',
            'email': 'alex@example.com',
            'password': 'secret123',
            'password_confirm': 'secret123',
        }
        data.update(overrides)
        return self.client.post(reverse('accounts:register'), data)

    def test_guest_is_redirected_from_home_to_login(self):
        response = self.client.get(reverse('sections:home'))
        self.assertRedirects(response, f"{reverse('accounts:login')}?next=/")

    def test_other_pages_are_open_for_guests(self):
        self.assertEqual(self.client.get(reverse('sections:news')).status_code, 200)

    def test_register_logs_user_in(self):
        response = self.register()
        self.assertRedirects(response, reverse('sections:home'))
        self.assertIn('alex', USERS)
        self.assertNotEqual(USERS['alex']['password'], 'secret123')
        home = self.client.get(reverse('sections:home'))
        self.assertContains(home, 'Добрий день, alex!')

    def test_passwords_must_match(self):
        response = self.register(password_confirm='other123')
        self.assertContains(response, 'Passwords do not match.')
        self.assertNotIn('alex', USERS)

    def test_login_must_be_unique(self):
        create_user('alex', 'old@example.com', 'secret123')
        response = self.register(username='Alex')
        self.assertContains(response, 'This login is already taken.')

    def test_login_with_wrong_password_fails(self):
        create_user('alex', 'alex@example.com', 'secret123')
        response = self.client.post(reverse('accounts:login'), {'username': 'alex', 'password': 'wrong'})
        self.assertContains(response, 'Invalid login or password.')
        self.assertEqual(self.client.get(reverse('sections:home')).status_code, 302)

    def test_login_redirects_to_next(self):
        create_user('alex', 'alex@example.com', 'secret123')
        response = self.client.post(reverse('accounts:login'), {'username': 'alex', 'password': 'secret123', 'next': '/'})
        self.assertRedirects(response, '/')

    def test_logout(self):
        self.register()
        response = self.client.post(reverse('accounts:logout'))
        self.assertRedirects(response, reverse('accounts:login'))
        self.assertEqual(self.client.get(reverse('sections:home')).status_code, 302)

    def test_logout_requires_post(self):
        self.assertEqual(self.client.get(reverse('accounts:logout')).status_code, 405)
