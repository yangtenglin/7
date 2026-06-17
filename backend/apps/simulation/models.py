from django.db import models
from django.conf import settings
from django.utils import timezone
from apps.classroom.models import Class, Team


class SimulationConfig(models.Model):
    name = models.CharField('配置名称', max_length=100)
    description = models.TextField('配置说明', blank=True, null=True)

    total_rounds = models.IntegerField('总回合数', default=12)
    initial_cash = models.DecimalField('初始资金(万元)', max_digits=15, decimal_places=2, default=1000)
    hotel_rooms = models.IntegerField('酒店房间数', default=200)

    base_demand = models.IntegerField('基础市场需求', default=1000)
    demand_growth_rate = models.FloatField('需求增长率', default=0.05)
    price_elasticity = models.FloatField('价格弹性系数', default=-1.5)
    advertising_elasticity = models.FloatField('广告弹性系数', default=0.3)
    service_elasticity = models.FloatField('服务弹性系数', default=0.2)

    fixed_cost = models.DecimalField('固定运营成本(万元)', max_digits=15, decimal_places=2, default=50)
    variable_cost_per_room = models.DecimalField('单房可变成本(元)', max_digits=10, decimal_places=2, default=150)

    profit_weight = models.FloatField('利润权重', default=0.4)
    market_share_weight = models.FloatField('市场份额权重', default=0.3)
    customer_satisfaction_weight = models.FloatField('客户满意度权重', default=0.3)

    min_price = models.DecimalField('最低房价(元)', max_digits=10, decimal_places=2, default=200)
    max_price = models.DecimalField('最高房价(元)', max_digits=10, decimal_places=2, default=2000)
    max_advertising = models.DecimalField('最大广告投入(万元)', max_digits=15, decimal_places=2, default=100)
    max_service_investment = models.DecimalField('最大服务投入(万元)', max_digits=15, decimal_places=2, default=50)

    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                   null=True, related_name='sim_configs')

    class Meta:
        verbose_name = '模拟配置'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class Simulation(models.Model):
    STATUS_CHOICES = (
        ('draft', '未开始'),
        ('in_progress', '进行中'),
        ('paused', '已暂停'),
        ('completed', '已完成'),
    )

    name = models.CharField('模拟名称', max_length=100)
    class_obj = models.OneToOneField(Class, on_delete=models.CASCADE, related_name='simulation', verbose_name='所属班级')
    config = models.ForeignKey(SimulationConfig, on_delete=models.PROTECT, related_name='simulations', verbose_name='模拟配置')
    description = models.TextField('模拟说明', blank=True, null=True)
    current_round = models.IntegerField('当前回合', default=0)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='draft')
    start_time = models.DateTimeField('开始时间', null=True, blank=True)
    end_time = models.DateTimeField('结束时间', null=True, blank=True)
    decision_deadline = models.DateTimeField('决策截止时间', null=True, blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        verbose_name = '模拟经营'
        verbose_name_plural = '模拟经营'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} - {self.class_obj.name}'

    @property
    def is_active(self):
        return self.status == 'in_progress'

    @property
    def can_submit_decision(self):
        if not self.is_active:
            return False
        if self.decision_deadline and timezone.now() > self.decision_deadline:
            return False
        return True

    def start(self):
        self.status = 'in_progress'
        self.current_round = 1
        self.start_time = timezone.now()
        self.save()

    def next_round(self):
        if self.current_round < self.config.total_rounds:
            self.current_round += 1
            self.save()
            return True
        else:
            self.status = 'completed'
            self.end_time = timezone.now()
            self.save()
            return False

    def pause(self):
        self.status = 'paused'
        self.save()

    def resume(self):
        self.status = 'in_progress'
        self.save()


class Round(models.Model):
    simulation = models.ForeignKey(Simulation, on_delete=models.CASCADE, related_name='rounds', verbose_name='模拟')
    round_number = models.IntegerField('回合数')
    market_demand = models.IntegerField('市场总需求', default=0)
    is_processed = models.BooleanField('是否已结算', default=False)
    processed_at = models.DateTimeField('结算时间', null=True, blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        verbose_name = '回合'
        verbose_name_plural = verbose_name
        unique_together = ('simulation', 'round_number')
        ordering = ['simulation', 'round_number']

    def __str__(self):
        return f'{self.simulation.name} - 第{self.round_number}回合'


class MarketCondition(models.Model):
    round = models.OneToOneField(Round, on_delete=models.CASCADE, related_name='market_condition', verbose_name='回合')
    economic_factor = models.FloatField('经济环境系数', default=1.0)
    season_factor = models.FloatField('季节系数', default=1.0)
    event_factor = models.FloatField('事件系数', default=1.0)
    event_description = models.CharField('事件描述', max_length=200, blank=True, null=True)
    actual_demand = models.IntegerField('实际市场需求', default=0)

    class Meta:
        verbose_name = '市场环境'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'第{self.round.round_number}回合市场环境'


class TeamRoundStatus(models.Model):
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='round_statuses', verbose_name='团队')
    round = models.ForeignKey(Round, on_delete=models.CASCADE, related_name='team_statuses', verbose_name='回合')
    has_submitted = models.BooleanField('是否已提交决策', default=False)
    submitted_at = models.DateTimeField('提交时间', null=True, blank=True)
    is_calculated = models.BooleanField('是否已计算结果', default=False)

    class Meta:
        verbose_name = '团队回合状态'
        verbose_name_plural = verbose_name
        unique_together = ('team', 'round')
        ordering = ['team', 'round']

    def __str__(self):
        return f'{self.team.name} - 第{self.round.round_number}回合'
