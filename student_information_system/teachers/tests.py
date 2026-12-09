from datetime import date

from django.test import TestCase
from django.urls import reverse

from .models import Teacher


class TeacherDirectoryTests(TestCase):
    databases = {'default', 'teachers'}

    def test_create_teacher_in_teacher_database(self):
        response = self.client.post(
            reverse('teacher_create'),
            {
                'first_name': 'Morgan',
                'last_name': 'Santos',
                'email': 'morgan.santos@example.com',
                'department': 'Science',
                'contact_number': '555-0100',
            },
        )

        self.assertRedirects(response, reverse('teacher_list'))
        teacher = Teacher.objects.get(email='morgan.santos@example.com')
        self.assertEqual(teacher._state.db, 'teachers')
        self.assertTrue(
            teacher.teacher_id.startswith(f'TC-{date.today().year}-')
        )
        self.assertContains(self.client.get(reverse('teacher_list')), 'Morgan')
