from django.shortcuts import redirect

class AuthMiddleware:
    def __init__(self , get_response):
        self.get_response = get_response

    def __call__(self, request):   #理解为白名单，不需要验证就可以直接登陆显示
        white_list = ["/login/"  , "/image/code/"]

        if request.path_info in white_list:   #如果请求的路径在白名单内就可以直接登录
            response = self.get_response(request)
            return response
        info_dict = request.session.get("info")    #读取用户当前的session查看是否已经登录
        if info_dict:
            return self.get_response(request)
        #没有登录就直接返回登录页面
        return redirect("/login/")
