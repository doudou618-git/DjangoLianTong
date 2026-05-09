from django.shortcuts import render , redirect
from liantong.utils.bootstrap import BootStrapModelForm
from liantong import models
from liantong.utils.pagination import Pagination


class StoreModelForm(BootStrapModelForm):
    class Meta:
        model = models.Store
        fields = "__all__"

    def __str__(self):
        return self.name
def store_list(request):
    form = StoreModelForm()

    search_data = request.GET.get("q" , "").strip()
    if search_data :
        queryset = models.Store.objects.filter(name__contains=search_data)
    else:
        queryset = models.Store.objects.all()


    page_object = Pagination(request, queryset , page_size=5)
    context = {
        "queryset": page_object.page_queryset,
        "page_string": page_object.html(),
        "form": form,
        "search_data": search_data
    }
    return render(request , 'store_list.html' , context)


def store_add(request):
    if request.method == "GET":
        form = StoreModelForm()
        return render(request, 'store_add.html' , {"form": form})
    else:
        form = StoreModelForm(data=request.POST)
        if form.is_valid():
            form.save()
            return redirect("/store/list/")
        else:
            return render(request, 'store_add.html' , {"form": form})



class StoreEditModelForm(BootStrapModelForm):
    class Meta:
        model = models.Store
        fields = "__all__"


def store_edit(request , nid):
    row_objects = models.Store.objects.filter(id=nid).first()
    if request.method == "GET":
        form = StoreEditModelForm(instance=row_objects)
        return render(request, 'store_edit.html' ,{"form": form} )
    else:
        form = StoreEditModelForm(data=request.POST , instance = row_objects)
        if form.is_valid():
            form.save()
            return redirect("/store/list/")
        else:
            return render(request, 'store_edit.html' , {"form": form})


def store_delete(request , nid):
    models.Store.objects.filter(id=nid).delete()
    return redirect("/store/list/")
