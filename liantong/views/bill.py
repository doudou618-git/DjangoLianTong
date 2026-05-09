from django.shortcuts import render , redirect
from liantong.utils.bootstrap import BootStrapModelForm
from liantong import models
from liantong.utils.pagination import Pagination
from django import forms


class BillModelForm(BootStrapModelForm):
    class Meta:
        model = models.Bill
        fields = ["user", "month", "money", "status"]

    def clean(self):
        cleaned_data = super().clean()
        user = cleaned_data.get('user')
        month = cleaned_data.get('month')

        if user and month:
            # 获取当前正在编辑的账单ID（如果有）
            bill_id = self.instance.id if self.instance else None

            # 查询是否存在相同用户和月份的账单
            queryset = models.Bill.objects.filter(user=user, month=month)

            # 如果是编辑操作，排除当前账单
            if bill_id:
                queryset = queryset.exclude(id=bill_id)

            if queryset.exists():
                raise forms.ValidationError("该用户在此月份已存在账单，请勿重复添加！")

        return cleaned_data




def bill_list(request):
    form = BillModelForm()
    search_data = request.GET.get("q", "").strip()
    query_conditions = {}
    if search_data:
        query_conditions["user__name__contains"] = search_data
    queryset = models.Bill.objects.filter(**query_conditions).select_related('user')

    page_object = Pagination(request, queryset, page_size=5)
    context = {
        "queryset": page_object.page_queryset,
        "page_string": page_object.html(),
        "form": form,
        "search_data": search_data
    }
    return render(request, 'bill_list.html' , context)



from django.http import JsonResponse
def bill_add(request):
    if request.method == "GET":
        form = BillModelForm()
        return render(request, 'bill_add.html' , {"form": form})
    else:
        form = BillModelForm(data=request.POST)
        if form.is_valid():
            form.save()
            # 如果是 AJAX 请求，返回 JSON 成功信号
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({"status": "success", "msg": "添加成功"})
            return redirect("/bill/list/")
        else:
            # 如果是 AJAX 请求，返回 JSON 错误信息
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                errors = form.errors.as_json()
                # 获取非字段错误（如联合唯一校验）
                non_field_errors = form.non_field_errors()
                return JsonResponse({"status": "error", "errors": form.errors, "non_field_errors": non_field_errors}, status=400)
            return render(request, 'bill_add.html' , {"form": form})



def bill_edit(request , nid):
    row_objects = models.Bill.objects.filter(id=nid).first()
    if request.method == "GET":
        form = BillModelForm(instance=row_objects)
        return render(request, 'bill_edit.html' ,{"form": form} )
    else:
        form = BillModelForm(data=request.POST , instance = row_objects)
        if form.is_valid():
            form.save()
            return redirect("/bill/list/")
        else:
            return render(request, 'bill_edit.html' , {"form": form})







def bill_delete(request , nid):
    models.Bill.objects.filter(id=nid).delete()
    return redirect( "/bill/list/")