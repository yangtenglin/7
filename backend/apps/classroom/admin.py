from django.contrib import admin
from .models import Course, Class, Enrollment, Team


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'teacher', 'class_count', 'created_at')
    list_filter = ('teacher', 'created_at')
    search_fields = ('name', 'code', 'description')
    ordering = ('-created_at',)

    def class_count(self, obj):
        return obj.classes.count()
    class_count.short_description = '班级数'


@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    list_display = ('name', 'course', 'year', 'semester', 'teacher', 'student_count', 'team_count', 'is_active', 'created_at')
    list_filter = ('course', 'year', 'semester', 'teacher', 'is_active')
    search_fields = ('name', 'description')
    ordering = ('-created_at',)

    def student_count(self, obj):
        return obj.enrollments.count()
    student_count.short_description = '学生数'

    def team_count(self, obj):
        return obj.teams.count()
    team_count.short_description = '团队数'


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'class_obj', 'team', 'status', 'enrolled_at')
    list_filter = ('status', 'enrolled_at', 'class_obj')
    search_fields = ('student__username', 'student__first_name', 'student__last_name')
    ordering = ('-enrolled_at',)


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ('name', 'class_obj', 'leader', 'member_count', 'created_at')
    list_filter = ('class_obj', 'created_at')
    search_fields = ('name', 'slogan')
    ordering = ('-created_at',)

    def member_count(self, obj):
        return obj.members.count()
    member_count.short_description = '成员数'
