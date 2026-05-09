from rest_framework import serializers
from liantong import models


class PackageSerializer(serializers.ModelSerializer):
    """套餐序列化器"""

    class Meta:
        model = models.Package
        fields = '__all__'


class StoreSerializer(serializers.ModelSerializer):
    """营业厅序列化器"""
    user_name = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = models.Store
        fields = '__all__'


class UserSerializer(serializers.ModelSerializer):
    """用户序列化器"""
    package_name = serializers.CharField(source='package.name', read_only=True)
    store_name = serializers.CharField(source='store.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = models.UserTable
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')

    def validate_phone(self, value):
        """验证手机号格式"""
        if not value.startswith('1') or len(value) != 11:
            raise serializers.ValidationError("手机号格式错误")
        if models.UserTable.objects.filter(phone=value).exclude(id=self.instance.id if self.instance else None).exists():
            raise serializers.ValidationError("手机号已存在")
        return value

    def validate_id_card(self, value):
        """验证身份证号"""
        if len(value) != 18:
            raise serializers.ValidationError("身份证号格式错误")
        if models.UserTable.objects.filter(id_card=value).exclude(id=self.instance.id if self.instance else None).exists():
            raise serializers.ValidationError("身份证号已存在")
        return value


class BillSerializer(serializers.ModelSerializer):
    """账单序列化器"""
    user_name = serializers.CharField(source='user.name', read_only=True)
    user_phone = serializers.CharField(source='user.phone', read_only=True)

    class Meta:
        model = models.Bill
        fields = '__all__'
        read_only_fields = ('created_at',)

    def validate(self, attrs):
        """验证用户和月份唯一性"""
        user = attrs.get('user')
        month = attrs.get('month')

        if user and month:
            if models.Bill.objects.filter(user=user, month=month).exists():
                raise serializers.ValidationError("该用户在此月份已存在账单")
        return attrs


class UserStatisticsSerializer(serializers.Serializer):
    """用户统计序列化器"""
    total = serializers.IntegerField()
    active = serializers.IntegerField()
    overdue = serializers.IntegerField()
    total_balance = serializers.IntegerField()


class BillStatisticsSerializer(serializers.Serializer):
    """账单统计序列化器"""
    total_bills = serializers.IntegerField()
    unpaid_bills = serializers.IntegerField()
    paid_bills = serializers.IntegerField()
    total_amount = serializers.IntegerField()
