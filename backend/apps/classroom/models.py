from django.db import models
from django.conf import settings
from django.utils import timezone


class Course(models.Model):
    name = models.CharField('课程名称', max_length=100)
    code = models.CharField('课程代码', max_length=50, unique=True)
    description = models.TextField('课程描述', blank=True, null=True)
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name='courses', verbose_name='授课教师',
                                limit_choices_to={'role__in': ['teacher', 'admin']})
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '课程'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} ({self.code})'


class Class(models.Model):
    SEMESTER_CHOICES = (
        ('spring', '春季学期'),
        ('autumn', '秋季学期'),
        ('summer', '夏季学期'),
    )

    name = models.CharField('班级名称', max_length=100)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='classes', verbose_name='所属课程')
    semester = models.CharField('学期', max_length=20, choices=SEMESTER_CHOICES, default='spring')
    year = models.IntegerField('年份', default=timezone.now().year)
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name='teaching_classes', verbose_name='班主任')
    max_teams = models.IntegerField('最大组数', default=8)
    students_per_team = models.IntegerField('每组人数', default=4)
    is_active = models.BooleanField('是否激活', default=True)
    description = models.TextField('班级说明', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        verbose_name = '班级'
        verbose_name_plural = '班级'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} - {self.year}{self.get_semester_display()}'

    @property
    def student_count(self):
        return self.enrollments.count()

    @property
    def team_count(self):
        return self.teams.count()


class Enrollment(models.Model):
    STATUS_CHOICES = (
        ('active', '在读'),
        ('dropped', '已退课'),
        ('completed', '已完成'),
    )

    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name='enrollments', verbose_name='学生',
                                limit_choices_to={'role': 'student'})
    class_obj = models.ForeignKey(Class, on_delete=models.CASCADE,
                                  related_name='enrollments', verbose_name='班级')
    team = models.ForeignKey('Team', on_delete=models.SET_NULL, null=True, blank=True,
                             related_name='members', verbose_name='所属团队')
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='active')
    enrolled_at = models.DateTimeField('选课时间', auto_now_add=True)

    class Meta:
        verbose_name = '选课记录'
        verbose_name_plural = verbose_name
        unique_together = ('student', 'class_obj')
        ordering = ['-enrolled_at']

    def __str__(self):
        return f'{self.student} - {self.class_obj}'


class Team(models.Model):
    name = models.CharField('团队名称', max_length=100)
    class_obj = models.ForeignKey(Class, on_delete=models.CASCADE,
                                  related_name='teams', verbose_name='所属班级')
    leader = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                               null=True, blank=True, related_name='leading_teams',
                               verbose_name='组长', limit_choices_to={'role': 'student'})
    logo = models.ImageField('团队Logo', upload_to='team_logos/', blank=True, null=True)
    slogan = models.CharField('团队口号', max_length=200, blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        verbose_name = '团队'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} ({self.class_obj.name})'

    @property
    def member_count(self):
        return self.members.count()

    @property
    def members_list(self):
        return list(self.members.values_list('student__username', flat=True))
