

from django.db import models
from django.contrib.auth.hashers import make_password, check_password

#管理员账户
class Admin(models.Model):
    username = models.CharField(max_length=32,verbose_name='管理员用户名' , unique=True)
    password = models.CharField(max_length=32,verbose_name='管理员密码')
    is_active = models.BooleanField(default=True, verbose_name='是否激活')
    last_login = models.DateTimeField(null=True, blank=True, verbose_name='最后登录时间')
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='创建时间',
    )

    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)

    def __str__(self):
        return self.username

    class Meta:
        verbose_name = '管理员'
        verbose_name_plural = '管理员'

#联通营业厅 #
class Store(models.Model):
    name = models.CharField(max_length=32,verbose_name='营业厅名称')
    address = models.CharField(max_length=32,verbose_name='营业厅地址')
    user = models.ForeignKey(verbose_name="负责人", to="Admin", on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    def __str__(self):
        return self.name

    class Meta:
        verbose_name = '营业厅'
        verbose_name_plural = '营业厅'
        indexes = [
            models.Index(fields=['name'], name='idx_store_name'),
        ]

#套餐表 Package
# 字段：套餐名称、月租、流量、通话时长
# 关系：一个套餐被多个用户办理（一对多）

class Package(models.Model):
    name = models.CharField(max_length=32,verbose_name='套餐名称' , unique=True)
    price_choices=(
        (19 , "19元"),
        (29 , "29元"),
        (39 , "39元"),
        (49 , "49元"),
        (59 , "59元"),
        (69 , "69元"),
    )
    price = models.IntegerField(verbose_name='月租' , choices=price_choices , default=19)
    flow_choices=(
        (19, "19GB"),
        (29, "29GB"),
        (39 , "39GB"),
        (49 , "49GB"),
        (59 , "59GB"),
        (69 , "69GB"),
    )
    flow = models.IntegerField(verbose_name='流量(GB)' ,choices=flow_choices , default=19)
    call_choices=(
        (190, "190分钟"),
        (290, "290分钟"),
        (390, "390分钟"),
        (490, "490分钟"),
        (590, "590分钟"),
        (690, "690分钟"),
    )
    call_time = models.IntegerField(verbose_name='通话时长(分钟)' , choices=call_choices , default=190)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = '套餐'
        verbose_name_plural = '套餐'
        indexes = [
            models.Index(fields=['price'], name='idx_package_price'),
        ]

class UserStatus(models.IntegerChoices):
    ACTIVE = 1, '未欠费'
    OVERDUE = 2, '已欠费'


class UserTable(models.Model):
    name = models.CharField(max_length=32, verbose_name='用户名')
    phone = models.CharField(max_length=11, verbose_name='手机号', db_index=True)
    id_card = models.CharField(max_length=18, verbose_name='身份证号', db_index=True)
    opening_date = models.DateField(verbose_name='开户时间')
    balance = models.IntegerField(verbose_name='余额', default=0)
    status = models.IntegerField(verbose_name='欠费状态', choices=UserStatus.choices, default=UserStatus.ACTIVE)

    package = models.ForeignKey(verbose_name="套餐", to="Package", on_delete=models.PROTECT)
    store = models.ForeignKey(verbose_name="所属营业厅", to="Store", on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = '用户'
        verbose_name_plural = '用户'
        indexes = [
            models.Index(fields=['phone'], name='idx_user_phone'),
            models.Index(fields=['status'], name='idx_user_status'),
            models.Index(fields=['store', 'package'], name='idx_user_store_package'),
            models.Index(fields=['opening_date'], name='idx_user_opening_date'),
        ]


class Bill(models.Model):
    user = models.ForeignKey(verbose_name="所属用户", to="UserTable", on_delete=models.CASCADE, related_name='bills')
    month = models.CharField(max_length=7, verbose_name="账单月份")
    money = models.IntegerField(verbose_name="当月费用")

    status_choices = (
        (1, "未缴费"),
        (2, "已缴费"),
    )
    status = models.IntegerField(verbose_name="缴费状态", choices=status_choices, default=1)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    paid_at = models.DateTimeField(null=True, blank=True, verbose_name='缴费时间')

    class Meta:
        verbose_name = '账单'
        verbose_name_plural = '账单'
        unique_together = (("user", "month"),)
        indexes = [
            models.Index(fields=['month'], name='idx_bill_month'),
            models.Index(fields=['status'], name='idx_bill_status'),
            models.Index(fields=['user', 'month'], name='idx_bill_user_month'),
        ]

    def __str__(self):
        return f"{self.user.name}-{self.month}"


