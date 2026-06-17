from django.db import models
from django.utils import timezone
from apps.classroom.models import Team
from apps.simulation.models import Round


class Decision(models.Model):
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='decisions', verbose_name='团队')
    round = models.ForeignKey(Round, on_delete=models.CASCADE, related_name='decisions', verbose_name='回合')
    price = models.DecimalField('房价(元)', max_digits=10, decimal_places=2)
    advertising = models.DecimalField('广告投入(万元)', max_digits=15, decimal_places=2)
    service_investment = models.DecimalField('服务投入(万元)', max_digits=15, decimal_places=2)
    staff_training = models.DecimalField('员工培训(万元)', max_digits=15, decimal_places=2, default=0)
    facility_upgrade = models.DecimalField('设施升级(万元)', max_digits=15, decimal_places=2, default=0)
    remarks = models.TextField('决策说明', blank=True, null=True)
    submitted_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, related_name='submitted_decisions')
    submitted_at = models.DateTimeField('提交时间', auto_now_add=True)
    is_final = models.BooleanField('是否最终版本', default=True)

    class Meta:
        verbose_name = '团队决策'
        verbose_name_plural = verbose_name
        unique_together = ('team', 'round')
        ordering = ['-submitted_at']

    def __str__(self):
        return f'{self.team.name} - 第{self.round.round_number}回合决策'

    @property
    def total_investment(self):
        return self.advertising + self.service_investment + self.staff_training + self.facility_upgrade


class OperationResult(models.Model):
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='results', verbose_name='团队')
    round = models.ForeignKey(Round, on_delete=models.CASCADE, related_name='results', verbose_name='回合')
    decision = models.OneToOneField(Decision, on_delete=models.CASCADE, related_name='result', verbose_name='对应决策')

    occupancy_rate = models.FloatField('入住率(%)', default=0)
    rooms_sold = models.IntegerField('售出房间数', default=0)
    room_revenue = models.DecimalField('客房收入(万元)', max_digits=15, decimal_places=2, default=0)
    other_revenue = models.DecimalField('其他收入(万元)', max_digits=15, decimal_places=2, default=0)
    total_revenue = models.DecimalField('总收入(万元)', max_digits=15, decimal_places=2, default=0)

    fixed_cost = models.DecimalField('固定成本(万元)', max_digits=15, decimal_places=2, default=0)
    variable_cost = models.DecimalField('可变成本(万元)', max_digits=15, decimal_places=2, default=0)
    advertising_cost = models.DecimalField('广告成本(万元)', max_digits=15, decimal_places=2, default=0)
    service_cost = models.DecimalField('服务成本(万元)', max_digits=15, decimal_places=2, default=0)
    training_cost = models.DecimalField('培训成本(万元)', max_digits=15, decimal_places=2, default=0)
    facility_cost = models.DecimalField('设施成本(万元)', max_digits=15, decimal_places=2, default=0)
    total_cost = models.DecimalField('总成本(万元)', max_digits=15, decimal_places=2, default=0)

    operating_profit = models.DecimalField('营业利润(万元)', max_digits=15, decimal_places=2, default=0)
    net_profit = models.DecimalField('净利润(万元)', max_digits=15, decimal_places=2, default=0)

    market_share = models.FloatField('市场份额(%)', default=0)
    customer_satisfaction = models.FloatField('客户满意度', default=0)
    service_quality = models.FloatField('服务质量评分', default=0)
    brand_awareness = models.FloatField('品牌知名度', default=0)

    cumulative_profit = models.DecimalField('累计利润(万元)', max_digits=15, decimal_places=2, default=0)
    cash_balance = models.DecimalField('现金余额(万元)', max_digits=15, decimal_places=2, default=0)

    calculated_at = models.DateTimeField('计算时间', auto_now_add=True)

    class Meta:
        verbose_name = '经营结果'
        verbose_name_plural = verbose_name
        unique_together = ('team', 'round')
        ordering = ['round', 'team']

    def __str__(self):
        return f'{self.team.name} - 第{self.round.round_number}回合结果'
