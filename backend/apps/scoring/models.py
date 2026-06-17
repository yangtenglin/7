from django.db import models
from apps.classroom.models import Team
from apps.simulation.models import Round, Simulation


class Score(models.Model):
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='scores', verbose_name='团队')
    round = models.ForeignKey(Round, on_delete=models.CASCADE, related_name='scores', verbose_name='回合')
    result = models.OneToOneField('decision.OperationResult', on_delete=models.CASCADE, related_name='score', verbose_name='经营结果')

    profit_score = models.FloatField('利润得分', default=0)
    market_share_score = models.FloatField('市场份额得分', default=0)
    customer_satisfaction_score = models.FloatField('客户满意度得分', default=0)
    growth_score = models.FloatField('成长得分', default=0)

    total_score = models.FloatField('综合得分', default=0)
    rank = models.IntegerField('排名', default=0)
    previous_rank = models.IntegerField('上轮排名', null=True, blank=True)
    rank_change = models.IntegerField('排名变化', default=0)

    teacher_comment = models.TextField('教师评语', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        verbose_name = '团队评分'
        verbose_name_plural = verbose_name
        unique_together = ('team', 'round')
        ordering = ['round', 'rank']

    def __str__(self):
        return f'{self.team.name} - 第{self.round.round_number}回合得分'


class FinalScore(models.Model):
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='final_scores', verbose_name='团队')
    simulation = models.ForeignKey(Simulation, on_delete=models.CASCADE, related_name='final_scores', verbose_name='模拟')

    avg_profit_score = models.FloatField('平均利润得分', default=0)
    avg_market_share_score = models.FloatField('平均市场份额得分', default=0)
    avg_customer_satisfaction_score = models.FloatField('平均客户满意度得分', default=0)
    total_score = models.FloatField('最终综合得分', default=0)
    final_rank = models.IntegerField('最终排名', default=0)

    total_profit = models.DecimalField('总利润(万元)', max_digits=15, decimal_places=2, default=0)
    final_market_share = models.FloatField('最终市场份额(%)', default=0)
    final_customer_satisfaction = models.FloatField('最终客户满意度', default=0)

    teacher_evaluation = models.TextField('教师评价', blank=True, null=True)
    grade = models.CharField('等级评定', max_length=10, blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        verbose_name = '最终成绩'
        verbose_name_plural = verbose_name
        unique_together = ('team', 'simulation')
        ordering = ['simulation', 'final_rank']

    def __str__(self):
        return f'{self.team.name} - 最终成绩'


class RankingHistory(models.Model):
    simulation = models.ForeignKey(Simulation, on_delete=models.CASCADE, related_name='ranking_histories', verbose_name='模拟')
    round_number = models.IntegerField('回合数')
    rankings = models.JSONField('排名数据', default=list)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        verbose_name = '排名历史'
        verbose_name_plural = verbose_name
        ordering = ['simulation', 'round_number']

    def __str__(self):
        return f'第{self.round_number}回合排名'
