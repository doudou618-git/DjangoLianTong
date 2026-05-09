"""
    管理员页面操作
"""
from django.shortcuts import render , redirect
from liantong.utils.bootstrap import BootStrapModelForm
from liantong.models import Admin
from liantong import models
from liantong.utils.pagination import Pagination
from django import forms
from django.core.exceptions import ValidationError
from liantong.utils.encrypt import md5


# Create your views here.

class AdminModelForm(BootStrapModelForm):
    class Meta:
        model = Admin
        fields = "__all__"

def admin_list(request):
    form = AdminModelForm()
    search_data = request.GET.get("q" , "").strip()
    if search_data:
        queryset = models.Admin.objects.filter(username__contains=search_data)
    else:
        queryset = models.Admin.objects.all()
    page_object = Pagination(request, queryset , page_size=5)

    context = {
        "queryset": page_object.page_queryset,
        "page_string": page_object.html(),
        "form": form,
        "search_data": search_data
    }
    return render(request , 'admin_list.html' , context)

class AdminAddModelForm(BootStrapModelForm):
    confirm_password = forms.CharField(
        label="确认密码",
        widget=forms.PasswordInput(render_value= True)  #用户输入错误之后, 密码不会删除
    )
    class Meta:
        model = models.Admin
        fields = "__all__"
        password = forms.CharField(
            label="密码",
            widget=forms.PasswordInput(render_value= True)
        )

    def clean_password(self):
        pwd = self.cleaned_data.get("password")
        return md5(pwd)

    def clean_confirm_password(self):
        pwd = self.cleaned_data.get("password")
        confirm = md5(self.cleaned_data.get("confirm_password"))
        if confirm != pwd:
            raise ValidationError("密码不一致")
        # 返回什么，此字段以后保存到数据库就是什么。
        return confirm
def admin_add(request):                #添加管理员
    if request.method == "GET":
        form = AdminAddModelForm()
        return render(request, 'admin_add.html' , {"form": form})
    else:
        form = AdminAddModelForm(data=request.POST)
        if form.is_valid():
            form.save()
            return redirect("/admin/list/")
        else:
            return render(request, 'admin_add.html' , {"form": form})



class AdminEditModelForm(BootStrapModelForm):
    class Meta:
        model = models.Admin
        fields = ["username", "password"]

def admin_edit(request , nid):
    row_objects = models.Admin.objects.filter(id=nid).first()
    if request.method == "GET":
        form = AdminEditModelForm(instance=row_objects)
        return render(request, 'admin_edit.html' ,{"form": form} )
    else:
        form = AdminEditModelForm(data=request.POST , instance = row_objects)
        if form.is_valid():
            form.save()
            return redirect("/admin/list/")
        else:
            return render(request, 'admin_edit.html' , {"form": form})



# def admin_delete(request , nid):
#     models.Admin.objects.filter(id=nid).delete()
#     return redirect( "/admin/list/")




from django.db.models import ProtectedError
def admin_delete(request, nid):
    """删除管理员（支持 AJAX）"""
    if request.method == 'POST':
        try:
            models.Admin.objects.filter(id=nid).delete()
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                from django.http import JsonResponse
                return JsonResponse({'status': 'success', 'message': '删除成功'})
        except ProtectedError as e:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                from django.http import JsonResponse
                return JsonResponse({'status': 'error', 'message': '无法删除该管理员，因为有营业厅数据正在使用该管理员作为负责人'}, status=400)
        except Exception as e:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                from django.http import JsonResponse
                return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return redirect("/admin/list/")


class AdminResetModelForm(BootStrapModelForm):
    confirm_password = forms.CharField(
        label="确认密码",
        widget=forms.PasswordInput(render_value= True)  #用户输入错误之后, 密码不会删除
    )
    username = forms.CharField(
        label="管理员用户名",
        required=False,
        disabled=True  # 或 readonly，禁用编辑
    )
    class Meta:
        model = models.Admin
        fields = ["username" , "password" ]
        widgets={
            'password': forms.PasswordInput(render_value=True)
        }
    def clean_password(self):
        pwd = self.cleaned_data.get("password")
        return md5(pwd)

    def clean_confirm_password(self):
        pwd = self.cleaned_data.get("password")
        confirm = md5(self.cleaned_data.get("confirm_password"))
        if confirm != pwd:
            raise ValidationError("密码不一致")
        # 返回什么，此字段以后保存到数据库就是什么。
        return confirm




def admin_reset(request , nid):
    row_objects = models.Admin.objects.filter(id=nid).first()
    if request.method == "GET":
        form = AdminResetModelForm(instance =row_objects)
        return render(request, 'admin_reset.html' , {"form": form})
    else:
        form = AdminResetModelForm(data=request.POST , instance = row_objects)
        if form.is_valid():
            form.save()
            return redirect("/admin/list/")
        else:
            return render(request, 'admin_reset.html' , {"form": form})

