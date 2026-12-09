from django.test import TestCase
from django.urls import reverse

from .models import Student


class StudentDirectoryTests(TestCase):
    def test_create_student_from_directory_form(self):
        response = self.client.post(
            reverse('student_create'),
            {
                'first_name': 'Ava',
                'middle_name': '',
                'last_name': 'Reyes',
                'age': 20,
                'course': 'BSIT',
                'email': 'ava.reyes@example.com',
                'year_level': 2,
                'student_id': '23-SC-1001',
            },
        )

        self.assertRedirects(response, reverse('student_list'))
        student = Student.objects.get(student_id='23-SC-1001')
        self.assertEqual(student.first_name, 'Ava')
        self.assertEqual(student.last_name, 'Reyes')

    def test_directory_lists_student_records(self):
        Student.objects.create(
            first_name='Ava',
            last_name='Reyes',
            age=20,
            course='BSIT',
            email='ava.reyes@example.com',
            year_level=2,
            student_id='23-SC-1001',
        )

        response = self.client.get(reverse('student_list'))

        self.assertContains(response, 'Ava')
        self.assertContains(response, '23-SC-1001')
