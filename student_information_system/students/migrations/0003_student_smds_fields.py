from django.db import migrations, models


def migrate_student_details(apps, schema_editor):
    Student = apps.get_model('students', 'Student')
    database = schema_editor.connection.alias

    for number, student in enumerate(
        Student.objects.using(database).order_by('pk').iterator(), start=1
    ):
        name_parts = (student.name or '').split()
        student.first_name = name_parts[0] if name_parts else ''
        student.middle_name = ' '.join(name_parts[1:-1]) or None
        student.last_name = name_parts[-1] if len(name_parts) > 1 else ''
        student.student_id = f'23-SC-{number:04d}'
        student.save(
            using=database,
            update_fields=[
                'first_name',
                'middle_name',
                'last_name',
                'student_id',
            ],
        )


class Migration(migrations.Migration):
    dependencies = [
        ('students', '0002_student_email'),
    ]

    operations = [
        migrations.AddField(
            model_name='student',
            name='first_name',
            field=models.CharField(default='', max_length=100),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='student',
            name='middle_name',
            field=models.CharField(blank=True, max_length=100, null=True),
        ),
        migrations.AddField(
            model_name='student',
            name='last_name',
            field=models.CharField(default='', max_length=100),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='student',
            name='student_id',
            field=models.CharField(default='', max_length=20),
        ),
        migrations.AddField(
            model_name='student',
            name='year_level',
            field=models.IntegerField(default=1),
        ),
        migrations.RunPython(migrate_student_details, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='student',
            name='student_id',
            field=models.CharField(max_length=20, unique=True),
        ),
        migrations.AlterField(
            model_name='student',
            name='email',
            field=models.EmailField(default='example@example.com', max_length=254, unique=True),
        ),
        migrations.RemoveField(
            model_name='student',
            name='name',
        ),
    ]
