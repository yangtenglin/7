#!/usr/bin/env python
import os
import sys
import django
from django.db import transaction

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotel_sim.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.classroom.models import Course, Class, Enrollment, Team
from apps.simulation.models import SimulationConfig, Simulation
from utils.simulation_engine import HotelSimulationEngine

User = get_user_model()


@transaction.atomic
def init_data():
    print('开始初始化数据...')

    if User.objects.filter(username='admin').exists():
        print('数据已存在，跳过初始化')
        return

    print('创建管理员用户...')
    admin = User.objects.create_superuser(
        username='admin',
        email='admin@hotel.edu',
        password='admin123',
        first_name='管理',
        last_name='员',
        role='admin',
        department='教务处'
    )

    print('创建教师用户...')
    teacher1 = User.objects.create_user(
        username='teacher1',
        email='teacher1@hotel.edu',
        password='teacher123',
        first_name='张',
        last_name='教授',
        role='teacher',
        department='酒店管理学院',
        student_id='T001'
    )

    teacher2 = User.objects.create_user(
        username='teacher2',
        email='teacher2@hotel.edu',
        password='teacher123',
        first_name='李',
        last_name='老师',
        role='teacher',
        department='工商管理学院',
        student_id='T002'
    )

    print('创建学生用户...')
    students = []
    for i in range(1, 25):
        student = User.objects.create_user(
            username=f'student{i:02d}',
            email=f'student{i:02d}@hotel.edu',
            password='student123',
            first_name=f'学生',
            last_name=f'{i:02d}',
            role='student',
            department='酒店管理学院',
            student_id=f'S{2024000 + i:07d}'
        )
        students.append(student)

    print('创建课程...')
    course1 = Course.objects.create(
        name='酒店管理模拟实训',
        code='HM202401',
        description='本课程通过模拟酒店经营，让学生掌握酒店管理的核心知识，包括定价策略、市场营销、成本控制等。',
        teacher=teacher1
    )

    course2 = Course.objects.create(
        name='企业经营战略',
        code='BS202401',
        description='通过模拟经营，培养学生的战略思维和团队协作能力。',
        teacher=teacher2
    )

    print('创建班级...')
    class1 = Class.objects.create(
        name='酒管2024级1班',
        course=course1,
        semester='spring',
        year=2024,
        teacher=teacher1,
        max_teams=6,
        students_per_team=4,
        description='酒店模拟经营教学班级，共24名学生，分为6个团队。'
    )

    print('添加学生到班级...')
    enrollments = []
    for student in students:
        enrollment = Enrollment(
            student=student,
            class_obj=class1,
            status='active'
        )
        enrollments.append(enrollment)
    Enrollment.objects.bulk_create(enrollments)

    print('创建团队...')
    team_names = ['星辰酒店', '锦绣酒店', '盛世酒店', '寰宇酒店', '润泽酒店', '辉煌酒店']
    teams = []
    for i, name in enumerate(team_names):
        team = Team.objects.create(
            name=name,
            class_obj=class1,
            leader=students[i * 4],
            slogan=f'团队{i + 1}，追求卓越，共创辉煌！'
        )
        teams.append(team)

    print('分配学生到团队...')
    for i, team in enumerate(teams):
        team_members = students[i * 4:(i + 1) * 4]
        Enrollment.objects.filter(
            student__in=team_members,
            class_obj=class1
        ).update(team=team)

    print('创建模拟配置...')
    config = SimulationConfig.objects.create(
        name='标准教学配置',
        description='适用于酒店管理教学的标准配置，12个回合，初始资金1000万。',
        total_rounds=12,
        initial_cash=1000,
        hotel_rooms=200,
        base_demand=1200,
        demand_growth_rate=0.03,
        price_elasticity=-1.8,
        advertising_elasticity=0.35,
        service_elasticity=0.25,
        fixed_cost=60,
        variable_cost_per_room=180,
        profit_weight=0.4,
        market_share_weight=0.3,
        customer_satisfaction_weight=0.3,
        min_price=200,
        max_price=1800,
        max_advertising=100,
        max_service_investment=50,
        created_by=admin
    )

    print('创建模拟经营...')
    simulation = Simulation.objects.create(
        name='酒管2024春季模拟经营',
        class_obj=class1,
        config=config,
        description='酒店管理专业2024春季学期模拟经营大赛'
    )

    print('启动模拟并处理初始回合...')
    simulation.start()

    from apps.decision.models import Decision
    from decimal import Decimal
    import random

    team_strategies = [
        {'price': 398, 'advertising': 15, 'service': 10, 'training': 5, 'facility': 3},
        {'price': 520, 'advertising': 25, 'service': 18, 'training': 8, 'facility': 5},
        {'price': 350, 'advertising': 10, 'service': 8, 'training': 3, 'facility': 2},
        {'price': 480, 'advertising': 20, 'service': 15, 'training': 6, 'facility': 4},
        {'price': 600, 'advertising': 30, 'service': 22, 'training': 10, 'facility': 8},
        {'price': 440, 'advertising': 18, 'service': 12, 'training': 5, 'facility': 3},
    ]

    rounds_to_process = 5

    for round_num in range(1, rounds_to_process + 1):
        print(f'  处理第{round_num}回合...')
        simulation.current_round = round_num
        simulation.save()

        from apps.simulation.models import Round
        round_obj, _ = Round.objects.get_or_create(
            simulation=simulation,
            round_number=round_num
        )

        for i, team in enumerate(teams):
            strategy = team_strategies[i]
            price_var = random.uniform(-30, 30)
            ad_var = random.uniform(-3, 3)
            svc_var = random.uniform(-2, 2)

            Decision.objects.update_or_create(
                team=team,
                round=round_obj,
                defaults={
                    'price': Decimal(str(round(strategy['price'] + price_var, 2))),
                    'advertising': Decimal(str(round(strategy['advertising'] + ad_var, 2))),
                    'service_investment': Decimal(str(round(strategy['service'] + svc_var, 2))),
                    'staff_training': Decimal(str(round(strategy['training'], 2))),
                    'facility_upgrade': Decimal(str(round(strategy['facility'], 2))),
                    'submitted_by': students[i * 4],
                    'remarks': f'第{round_num}回合经营决策'
                }
            )

        engine = HotelSimulationEngine(simulation.id)
        result = engine.process_round(round_num)
        print(f'  第{round_num}回合处理完成: {result.get("results_count", 0)}个团队结果')

    print('计算最终成绩...')
    engine = HotelSimulationEngine(simulation.id)
    engine.calculate_final_scores()

    print('添加教师评语...')
    from apps.scoring.models import Score
    comments = [
        '经营策略稳健，利润增长持续，继续保持！',
        '市场策略积极，但需注意成本控制。',
        '定价偏低导致利润不足，建议适当提价。',
        '品牌建设出色，市场份额持续增长。',
        '服务质量投入充分，客户满意度领先。',
        '综合表现均衡，建议加强差异化竞争。',
    ]
    for i, team in enumerate(teams):
        latest_score = Score.objects.filter(
            team=team,
            round__simulation=simulation
        ).order_by('-round__round_number').first()
        if latest_score:
            latest_score.teacher_comment = comments[i]
            latest_score.save()

    print('=' * 60)
    print('数据初始化完成！')
    print('=' * 60)
    print('管理员账号: admin / admin123')
    print('教师账号: teacher1 / teacher123')
    print('学生账号: student01 ~ student24 / student123')
    print('=' * 60)
    print(f'课程: {course1.name} ({course1.code})')
    print(f'班级: {class1.name}')
    print(f'团队数: {len(teams)}')
    print(f'学生数: {len(students)}')
    print(f'模拟: {simulation.name}')
    print(f'已处理回合: {rounds_to_process} / {config.total_rounds}')
    print(f'模拟状态: {simulation.get_status_display()}')
    print('=' * 60)


if __name__ == '__main__':
    init_data()
