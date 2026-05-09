from django.shortcuts import render , redirect
from liantong.utils.bootstrap import BootStrapModelForm
from liantong.models import UserTable
from liantong import models
from liantong.utils.pagination import Pagination
from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator

class UserModelForm(BootStrapModelForm):
    phone = forms.CharField(
        label="手机号",
        validators=[RegexValidator(r'^1[3-9]\d{9}$', '手机号必须以1开头，且为11位数字')],
    )
    id_card = forms.CharField(
        label="身份证号",
        validators=[RegexValidator(r'^\d{17}[\dXx]$', '身份证号格式错误（应为18位，最后一位可以是数字或X）')],
    )
    class Meta:
        model = UserTable
        fields = "__all__"

    def clean_phone(self):
        text_phone = self.cleaned_data.get("phone")  #当前用户输入的手机号
        exists = UserTable.objects.filter(phone=text_phone).exclude(id=self.instance.pk).exists()  #self.instance.pk 获取当前对象
        if exists:
            raise ValidationError("手机号已存在")
        return text_phone
    def clean_id_card(self):
        text_id_card = self.cleaned_data.get("id_card")
        exists = UserTable.objects.filter(id_card=text_id_card).exclude(id=self.instance.pk).exists()
        if exists:
            raise ValidationError("身份证号已存在")
        return text_id_card




    def __str__(self):
        return self.name




def user_list(request):

    form = UserModelForm()
    search_name = request.GET.get("name", "").strip()
    search_phone = request.GET.get("phone", "").strip()
    search_package = request.GET.get("package", "")
    search_status = request.GET.get("status", "")
    search_store = request.GET.get("store", "")
    query_conditions={}
    if search_name:
        query_conditions["name__contains"] = search_name
    if search_phone:
        query_conditions["phone__contains"] = search_phone
    if search_package:
        query_conditions["package_id"] = search_package
    if search_status:
        query_conditions["status"] = search_status
    if search_store:
        query_conditions["store_id"] = search_store
    queryset = UserTable.objects.filter(**query_conditions)
    page_object = Pagination(request, queryset , page_size=5)
    context = {
        "queryset": page_object.page_queryset,
        "page_string": page_object.html(),
        "form": form,
        "search_name": search_name,
        "search_phone": search_phone,
        "search_package": search_package,
        "search_status": search_status,
        "search_store": search_store,
        "package_list": models.Package.objects.all(),
        "store_list": models.Store.objects.all(),
    }
    return render(request, 'user_list.html' , context)





def user_add(request):
    if request.method == "GET":
        form = UserModelForm()
        return render(request, 'user_add.html' , {"form": form})
    else:
        form = UserModelForm(data=request.POST)
        if form.is_valid():
            form.save()
            return redirect("/user/list/")
        else:
            return render(request, 'user_add.html' , {"form": form})



def user_edit(request , nid):
    row_objects = models.UserTable.objects.filter(id=nid).first()
    if request.method == "GET":
        form = UserModelForm(instance=row_objects)
        return render(request, 'user_edit.html' ,{"form": form} )
    else:
        form = UserModelForm(data=request.POST , instance = row_objects)
        if form.is_valid():
            form.save()
            return redirect("/user/list/")
        else:
            return render(request, 'user_edit.html' , {"form": form})


def user_delete(request , nid):
    models.UserTable.objects.filter(id=nid).delete()
    return redirect("/user/list/")


def user_toggle_status(request, nid):
    """使用AJAX切换用户欠费状态"""
    if request.method == 'POST':
        user_obj = models.UserTable.objects.filter(id=nid).first()
        if user_obj:
            # 切换状态: 1->2 或 2->1
            if user_obj.status == 1:
                user_obj.status = 2
            else:
                user_obj.status = 1
            user_obj.save()
            # 返回JSON响应
            from django.http import JsonResponse
            return JsonResponse({
                'status': 'success',
                'new_status': user_obj.status,
                'new_status_display': user_obj.get_status_display()
            })
        else:
            from django.http import JsonResponse
            return JsonResponse({'status': 'error', 'message': '用户不存在'})
    else:
        from django.http import JsonResponse
        return JsonResponse({'status': 'error', 'message': '请求方法错误'})

