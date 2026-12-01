from datetime import date

from django.test import TestCase
from django.urls import reverse

from sections.models import Client, Department, Employee, NewsPost, Project

from .views import ENTITIES


class DashboardTests(TestCase):
    def test_all_pages_open(self):
        self.assertEqual(self.client.get(reverse('dashboard:index')).status_code, 200)
        for key in ENTITIES:
            response = self.client.get(reverse('dashboard:entity', args=[key]))
            self.assertEqual(response.status_code, 200, key)

    def test_unknown_entity_returns_404(self):
        self.assertEqual(self.client.get('/dashboard/unknown/').status_code, 404)

    def test_create_department(self):
        url = reverse('dashboard:entity', args=['departments'])
        response = self.client.post(url, {'name': 'Development', 'phone': '123', 'created_at': '2020-01-15'}, follow=True)
        self.assertRedirects(response, url)
        self.assertTrue(Department.objects.filter(name='Development').exists())
        self.assertContains(response, 'was added')

    def test_invalid_form_shows_errors(self):
        url = reverse('dashboard:entity', args=['clients'])
        response = self.client.post(url, {'name': '', 'industry': 'IT', 'email': 'wrong'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'form-error')
        self.assertEqual(Client.objects.count(), 0)

    def test_edit_and_update_employee(self):
        department = Department.objects.create(name='QA', created_at=date(2020, 1, 1))
        employee = Employee.objects.create(first_name='Sarah', last_name='Wilson', position='Tester', department=department)
        url = reverse('dashboard:entity', args=['employees'])
        response = self.client.get(url, {'edit': employee.pk})
        self.assertContains(response, 'value="Sarah"')
        self.client.post(url, {
            'pk': employee.pk,
            'first_name': 'Sarah',
            'last_name': 'Wilson',
            'position': 'Head of QA',
            'email': 'sarah@example.com',
            'department': department.pk,
        })
        employee.refresh_from_db()
        self.assertEqual(employee.position, 'Head of QA')
        self.assertEqual(Employee.objects.count(), 1)

    def test_delete_client_cascades_projects(self):
        client = Client.objects.create(name='ShopLine', industry='Retail', email='shop@example.com')
        Project.objects.create(title='Store', description='Online store', start_date=date(2024, 5, 1), client=client)
        self.client.post(reverse('dashboard:entity', args=['clients']), {'action': 'delete', 'pk': client.pk})
        self.assertEqual(Client.objects.count(), 0)
        self.assertEqual(Project.objects.count(), 0)

    def test_news_table_shows_category_label(self):
        NewsPost.objects.create(title='Meetup', text='Python meetup', category='events')
        response = self.client.get(reverse('dashboard:entity', args=['news']))
        self.assertContains(response, '<td>Events</td>', html=True)
