from io import BytesIO
from django.shortcuts import render , redirect , HttpResponse
from liantong.utils.bootstrap import BootStrapForm

from liantong import models
from liantong.utils.code import check_code

from django import forms
from django.core.exceptions import ValidationError
from liantong.utils.encrypt import md5

#登录账号验证时应该用Form而不能用ModelForm ， 用户信息(增删改查等)再用ModelForm , 登录用Form ,不涉及增删改查 , Form用不到.save()
class LoginForm(BootStrapForm):
    username = forms.CharField(
        label="用户名",
        widget=forms.TextInput,
        required=True,  #用户必须写入
    )
    password = forms.CharField(
        label="密码",
        widget=forms.PasswordInput(render_value=True),  #密码输错之后不会重新刷新
        required=True,
    )
    code = forms.CharField(
        label="验证码",
        widget=forms.TextInput,
        required=True,
    )
    def clean_password(self):
        password = self.cleaned_data.get("password")
        return md5(password)

# def login( request):
#     if request.method == "GET":
#         form = LoginForm()
#         return render(request, 'login.html'  , {"form": form})
#     else:
#         form = LoginForm(data=request.POST)
#         # 验证成功
#         if form.is_valid():
#             user_input_code = form.cleaned_data.pop("code")  # 用户输入的验证码 ，取出并从clean_data中删除 ， 方便后面使用
#             code = request.session.get("image_code", "")  # session中保存的验证码
#             if user_input_code.lower() != code.lower():  #验证码不一致
#                 form.add_error("code", ValidationError("验证码错误"))
#                 return render(request, 'login.html'  , {"form": form})
#             else:
#                 admin_object = models.Admin.objects.filter(**form.cleaned_data).first() #去数据库获取用户名跟密码
#                 if not admin_object:
#                     form.add_error("password", ValidationError("用户名或密码错误"))  #在密码下面一行显示错误信息
#                     return render(request, 'login.html'  , {"form": form})
#                 else:
#                     #用户名和密码正确
#                     # 网站生成随机字符串; 写到用户浏览器的cookie中；在写入到session中；
#                     request.session["info"] = {"id": admin_object.id, "username": admin_object.username}
#                     request.session.set_expiry(60 * 60 * 24 * 7)  #保存7天
#                     return redirect("/admin/list/")
#         else:
#             return render(request, 'login.html'  , {"form": form})


# ... existing code ...

def login(request):
    if request.method == "GET":
        form = LoginForm()
        return render(request, 'login.html', {"form": form})
    else:
        form = LoginForm(data=request.POST)

        print("=" * 50)
        print("【登录调试信息】")
        print(f"POST数据: {request.POST}")
        print(f"表单是否有效: {form.is_valid()}")

        if not form.is_valid():
            print(f"表单错误: {form.errors}")

        if form.is_valid():
            user_input_code = form.cleaned_data.pop("code")
            code = request.session.get("image_code", "")

            print(f"用户输入验证码: '{user_input_code}'")
            print(f"Session中验证码: '{code}'")
            print(f"验证码是否匹配: {user_input_code.lower() == code.lower()}")
            print(f"用户名: {form.cleaned_data.get('username')}")
            print(f"密码(MD5): {form.cleaned_data.get('password')}")

            if user_input_code.lower() != code.lower():
                print("❌ 验证码错误")
                form.add_error("code", ValidationError("验证码错误"))
                print("=" * 50)
                return render(request, 'login.html', {"form": form})
            else:
                print("✓ 验证码正确，查询数据库...")
                admin_object = models.Admin.objects.filter(**form.cleaned_data).first()
                print(f"数据库查询结果: {admin_object}")

                if not admin_object:
                    print("❌ 用户名或密码错误")
                    form.add_error("password", ValidationError("用户名或密码错误"))
                    print("=" * 50)
                    return render(request, 'login.html', {"form": form})
                else:
                    print(f"✓ 登录成功！用户ID: {admin_object.id}")
                    request.session["info"] = {"id": admin_object.id, "username": admin_object.username}
                    request.session.set_expiry(60 * 60 * 24 * 7)
                    print("=" * 50)
                    return redirect("/admin/list/")
        else:
            print("=" * 50)
            return render(request, 'login.html', {"form": form})


# ... existing code ...


# ... existing code ...


def image_code(request):
    img , code_string = check_code()  #调用pillow 生成图片
    request.session["image_code"] = code_string  #保存在session中 ， 保存的是验证码
    request.session.set_expiry(60)  #验证码过期时间为60秒
#将图片转为二进制流返回给浏览器
    stream = BytesIO()
    img.save(stream, "png")
    return HttpResponse(stream.getvalue())


def logout(request):
    """注销登录"""
    request.session.clear()
    return redirect("/login/")




