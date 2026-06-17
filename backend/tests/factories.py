import uuid
from decimal import Decimal
from django.contrib.auth import get_user_model
from apps.classroom.models import Course, Class, Enrollment, Team
from apps.simulation.models import SimulationConfig, Simulation, Round
from apps.decision.models import Decision
from utils.simulation_engine import HotelSimulationEngine

User = get_user_model()


class UserFactory:
    _teacher_counter = 0
    _student_counter = 0
    _course_counter = 0
    _test_id = None

    @staticmethod
    def reset_counters():
        UserFactory._teacher_counter = 0
        UserFactory._student_counter = 0
        UserFactory._course_counter = 0
        UserFactory._test_id = uuid.uuid4().hex[:8]

    @staticmethod
    def create_teacher(username=None, password='test123456', **kwargs):
        UserFactory._teacher_counter += 1
        if UserFactory._test_id is None:
            UserFactory.reset_counters()
        prefix = f't{UserFactory._test_id}_'
        if username is None:
            username = f'{prefix}teacher_{UserFactory._teacher_counter}'
        defaults = {
            'email': f'{username}@test.edu',
            'first_name': '测试',
            'last_name': f'教师{UserFactory._teacher_counter}',
            'role': 'teacher',
            'department': '酒店管理学院',
            'student_id': f'T{UserFactory._teacher_counter:05d}',
            'is_staff': False
        }
        defaults.update(kwargs)
        return User.objects.create_user(username=username, password=password, **defaults)

    @staticmethod
    def create_student(username=None, password='test123456', **kwargs):
        UserFactory._student_counter += 1
        if UserFactory._test_id is None:
            UserFactory.reset_counters()
        prefix = f't{UserFactory._test_id}_'
        if username is None:
            username = f'{prefix}student{UserFactory._student_counter:02d}'
        defaults = {
            'email': f'{username}@test.edu',
            'first_name': '测试',
            'last_name': f'{UserFactory._student_counter:02d}',
            'role': 'student',
            'department': '酒店管理学院',
            'student_id': f'S{UserFactory._student_counter:07d}'
        }
        defaults.update(kwargs)
        return User.objects.create_user(username=username, password=password, **defaults)

    @staticmethod
    def create_admin(username='admin_test', password='test123456'):
        return User.objects.create_superuser(
            username=username,
            email='admin_test@test.edu',
            password=password,
            first_name='系统',
            last_name='管理员',
            role='admin',
            department='教务处'
        )


class ClassroomFactory:
    @staticmethod
    def create_course(teacher, name='酒店管理模拟实训', code=None, **kwargs):
        UserFactory._course_counter += 1
        if UserFactory._test_id is None:
            UserFactory.reset_counters()
        prefix = f'C{UserFactory._test_id}_'
        if code is None:
            code = f'{prefix}HM{UserFactory._course_counter:04d}'
        defaults = {
            'description': '测试课程描述'
        }
        defaults.update(kwargs)
        return Course.objects.create(name=name, code=code, teacher=teacher, **defaults)

    @staticmethod
    def create_class(course, teacher, name='测试班级', **kwargs):
        defaults = {
            'semester': 'spring',
            'year': 2024,
            'max_teams': 4,
            'students_per_team': 3,
            'description': '测试班级描述'
        }
        defaults.update(kwargs)
        return Class.objects.create(name=name, course=course, teacher=teacher, **defaults)

    @staticmethod
    def create_enrollment(student, class_obj, team=None):
        return Enrollment.objects.create(
            student=student,
            class_obj=class_obj,
            team=team,
            status='active'
        )

    @staticmethod
    def create_team(class_obj, name, leader=None, **kwargs):
        defaults = {
            'slogan': f'{name}，追求卓越！'
        }
        defaults.update(kwargs)
        return Team.objects.create(name=name, class_obj=class_obj, leader=leader, **defaults)

    @staticmethod
    def create_full_classroom(teacher, student_count=12, team_count=4):
        course = ClassroomFactory.create_course(teacher)
        class_obj = ClassroomFactory.create_class(course, teacher, max_teams=team_count, students_per_team=student_count // team_count)

        students = []
        for i in range(1, student_count + 1):
            student = UserFactory.create_student()
            students.append(student)

        team_names = ['星辰酒店', '锦绣酒店', '盛世酒店', '寰宇酒店', '润泽酒店', '辉煌酒店']
        teams = []
        students_per_team = student_count // team_count

        for i in range(team_count):
            team = ClassroomFactory.create_team(
                class_obj,
                team_names[i],
                leader=students[i * students_per_team]
            )
            teams.append(team)

            for j in range(students_per_team):
                student_idx = i * students_per_team + j
                ClassroomFactory.create_enrollment(students[student_idx], class_obj, team)

        return {
            'course': course,
            'class_obj': class_obj,
            'teacher': teacher,
            'students': students,
            'teams': teams
        }


class SimulationFactory:
    @staticmethod
    def create_config(name='测试配置', created_by=None, **kwargs):
        defaults = {
            'description': '测试模拟配置',
            'total_rounds': 6,
            'initial_cash': 1000,
            'hotel_rooms': 200,
            'base_demand': 1000,
            'demand_growth_rate': 0.03,
            'price_elasticity': -1.5,
            'advertising_elasticity': 0.3,
            'service_elasticity': 0.2,
            'fixed_cost': 50,
            'variable_cost_per_room': 150,
            'profit_weight': 0.4,
            'market_share_weight': 0.3,
            'customer_satisfaction_weight': 0.3,
            'min_price': 200,
            'max_price': 2000,
            'max_advertising': 100,
            'max_service_investment': 50,
        }
        defaults.update(kwargs)
        return SimulationConfig.objects.create(name=name, created_by=created_by, **defaults)

    @staticmethod
    def create_simulation(class_obj, config, name='测试模拟经营', **kwargs):
        defaults = {
            'description': '测试模拟经营描述'
        }
        defaults.update(kwargs)
        return Simulation.objects.create(name=name, class_obj=class_obj, config=config, **defaults)

    @staticmethod
    def create_full_simulation(classroom_data, config=None):
        teacher = classroom_data['teacher']
        class_obj = classroom_data['class_obj']

        if config is None:
            config = SimulationFactory.create_config(created_by=teacher, total_rounds=6)

        simulation = SimulationFactory.create_simulation(class_obj, config)
        simulation.start()

        engine = HotelSimulationEngine(simulation.id)
        engine.initialize_team_statuses()

        return {
            'simulation': simulation,
            'config': config,
            'engine': engine
        }


class DecisionFactory:
    @staticmethod
    def create_decision(team, round_obj, submitted_by=None, **kwargs):
        defaults = {
            'price': Decimal('450.00'),
            'advertising': Decimal('20.00'),
            'service_investment': Decimal('15.00'),
            'staff_training': Decimal('5.00'),
            'facility_upgrade': Decimal('3.00'),
            'remarks': '测试决策',
            'submitted_by': submitted_by,
            'is_final': True
        }
        defaults.update(kwargs)
        return Decision.objects.create(team=team, round=round_obj, **defaults)

    @staticmethod
    def submit_team_decisions(simulation, teams, strategies, round_number, submitted_by_map=None):
        round_obj, _ = Round.objects.get_or_create(
            simulation=simulation,
            round_number=round_number
        )

        decisions = []
        for i, team in enumerate(teams):
            strategy = strategies[i] if i < len(strategies) else strategies[0]
            submitter = submitted_by_map.get(team.id) if submitted_by_map else None

            decision = DecisionFactory.create_decision(
                team=team,
                round_obj=round_obj,
                submitted_by=submitter,
                **strategy
            )
            decisions.append(decision)

        return decisions, round_obj

    @staticmethod
    def get_default_strategies():
        return [
            {'price': Decimal('398.00'), 'advertising': Decimal('15.00'), 'service_investment': Decimal('10.00'),
             'staff_training': Decimal('5.00'), 'facility_upgrade': Decimal('3.00'), 'remarks': '经济型策略'},
            {'price': Decimal('520.00'), 'advertising': Decimal('25.00'), 'service_investment': Decimal('18.00'),
             'staff_training': Decimal('8.00'), 'facility_upgrade': Decimal('5.00'), 'remarks': '品质型策略'},
            {'price': Decimal('350.00'), 'advertising': Decimal('10.00'), 'service_investment': Decimal('8.00'),
             'staff_training': Decimal('3.00'), 'facility_upgrade': Decimal('2.00'), 'remarks': '成本领先型'},
            {'price': Decimal('480.00'), 'advertising': Decimal('20.00'), 'service_investment': Decimal('15.00'),
             'staff_training': Decimal('6.00'), 'facility_upgrade': Decimal('4.00'), 'remarks': '均衡型策略'},
        ]
