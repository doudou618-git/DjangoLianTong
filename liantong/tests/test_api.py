from django.test import TestCase
from liantong import models
from rest_framework.test import APIClient
from django.contrib.auth.hashers import make_password
import json


class UserAPITestCase(TestCase):
    """用户API测试"""

    def setUp(self):
        """测试前准备"""
        self.client = APIClient()

        # 创建管理员
        self.admin = models.Admin.objects.create(
            username='testadmin',
            password=make_password('testpass123'),
            is_active=True
        )

        # 创建套餐
        self.package = models.Package.objects.create(
            name='测试套餐',
            price=59,
            flow=59,
            call_time=590
        )

        # 创建营业厅
        self.store = models.Store.objects.create(
            name='测试营业厅',
            address='测试地址',
            user=self.admin
        )

        # 创建用户
        self.user = models.UserTable.objects.create(
            name='测试用户',
            phone='13800138000',
            id_card='110101199001011234',
            balance=100,
            package=self.package,
            store=self.store
        )

        # 登录获取token
        response = self.client.post('/api/auth/login/', {
            'username': 'testadmin',
            'password': 'testpass123'
        })
        self.token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')

    def test_get_user_list(self):
        """测试获取用户列表"""
        response = self.client.get('/api/users/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('results', response.data)

    def test_create_user(self):
        """测试创建用户"""
        data = {
            'name': '新用户',
            'phone': '13900139000',
            'id_card': '110101199002022345',
            'balance': 50,
            'package': self.package.id,
            'store': self.store.id,
            'opening_data': '2024-01-01'
        }
        response = self.client.post('/api/users/', data)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(models.UserTable.objects.count(), 2)
