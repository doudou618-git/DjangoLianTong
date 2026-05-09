from django.shortcuts import render , redirect
from liantong.utils.bootstrap import BootStrapModelForm
from liantong import models
from liantong.utils.pagination import Pagination




class PackageModelForm(BootStrapModelForm):
    class Meta:
        model = models.Package
        fields = "__all__"
def package_list(request):
    form = PackageModelForm()
    search_data = request.GET.get("q" , "").strip()
    if search_data:
        queryset = models.Package.objects.filter(name__contains=search_data)
    else:
        queryset = models.Package.objects.all()
    page_object = Pagination(request, queryset , page_size=5)
    context = {
        "queryset": page_object.page_queryset,
        "form": form,
        "page_string": page_object.html(),
        "search_data": search_data
    }
    return render(request , 'package_list.html' ,  context)


def package_add(request):
    if request.method == "GET":
        form = PackageModelForm()
        return render(request, 'package_add.html' , {"form": form})
    else:
        form = PackageModelForm(data=request.POST)
        if form.is_valid():
            form.save()
            return redirect("/package/list/")
        else:
            return render(request, 'package_add.html' , {"form": form})


def package_edit(request , nid):
    row_objects = models.Package.objects.filter(id=nid).first()
    if request.method == "GET":
        form = PackageModelForm(instance=row_objects)
        return render(request, 'package_edit.html' ,{"form": form} )
    else:
        form = PackageModelForm(data=request.POST , instance = row_objects)
        if form.is_valid():
            form.save()
            return redirect("/package/list/")
        else:
            return render(request, 'package_edit.html' , {"form": form})


def package_delete(request , nid):
    models.Package.objects.filter(id=nid).delete()
    return redirect( "/package/list/")