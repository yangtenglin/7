from rest_framework import serializers
from .models import Course, Class, Enrollment, Team
from apps.accounts.serializers import UserSerializer


class CourseSerializer(serializers.ModelSerializer):
    teacher_info = UserSerializer(source='teacher', read_only=True)
    class_count = serializers.IntegerField(source='classes.count', read_only=True)

    class Meta:
        model = Course
        fields = ['id', 'name', 'code', 'description', 'teacher', 'teacher_info',
                  'class_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class ClassSerializer(serializers.ModelSerializer):
    course_info = CourseSerializer(source='course', read_only=True)
    teacher_info = UserSerializer(source='teacher', read_only=True)
    semester_display = serializers.CharField(source='get_semester_display', read_only=True)
    student_count = serializers.IntegerField(read_only=True)
    team_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Class
        fields = ['id', 'name', 'course', 'course_info', 'semester', 'semester_display',
                  'year', 'teacher', 'teacher_info', 'max_teams', 'students_per_team',
                  'is_active', 'description', 'student_count', 'team_count', 'created_at']
        read_only_fields = ['id', 'created_at']


class TeamSerializer(serializers.ModelSerializer):
    class_info = ClassSerializer(source='class_obj', read_only=True)
    leader_info = UserSerializer(source='leader', read_only=True)
    member_count = serializers.IntegerField(read_only=True)
    members = serializers.SerializerMethodField()

    class Meta:
        model = Team
        fields = ['id', 'name', 'class_obj', 'class_info', 'leader', 'leader_info',
                  'logo', 'slogan', 'member_count', 'members', 'created_at']
        read_only_fields = ['id', 'created_at']

    def get_members(self, obj):
        enrollments = obj.members.select_related('student').all()
        return UserSerializer([e.student for e in enrollments], many=True).data


class EnrollmentSerializer(serializers.ModelSerializer):
    student_info = UserSerializer(source='student', read_only=True)
    class_info = ClassSerializer(source='class_obj', read_only=True)
    team_info = TeamSerializer(source='team', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Enrollment
        fields = ['id', 'student', 'student_info', 'class_obj', 'class_info',
                  'team', 'team_info', 'status', 'status_display', 'enrolled_at']
        read_only_fields = ['id', 'enrolled_at']


class EnrollmentCreateSerializer(serializers.Serializer):
    student_ids = serializers.ListField(child=serializers.IntegerField())
    class_id = serializers.IntegerField()

    def validate_class_id(self, value):
        try:
            return Class.objects.get(id=value)
        except Class.DoesNotExist:
            raise serializers.ValidationError('班级不存在')

    def validate_student_ids(self, value):
        from apps.accounts.models import User
        students = User.objects.filter(id__in=value, role='student')
        if students.count() != len(value):
            raise serializers.ValidationError('部分学生不存在或不是学生角色')
        return students


class TeamCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100)
    class_id = serializers.IntegerField()
    leader_id = serializers.IntegerField(required=False, allow_null=True)
    member_ids = serializers.ListField(child=serializers.IntegerField(), default=list)
    slogan = serializers.CharField(max_length=200, required=False, allow_blank=True)

    def validate_class_id(self, value):
        try:
            return Class.objects.get(id=value)
        except Class.DoesNotExist:
            raise serializers.ValidationError('班级不存在')

    def validate_leader_id(self, value):
        if value is None:
            return None
        from apps.accounts.models import User
        try:
            return User.objects.get(id=value, role='student')
        except User.DoesNotExist:
            raise serializers.ValidationError('组长不存在或不是学生角色')

    def validate_member_ids(self, value):
        from apps.accounts.models import User
        students = User.objects.filter(id__in=value, role='student')
        if students.count() != len(value):
            raise serializers.ValidationError('部分学生不存在或不是学生角色')
        return students
