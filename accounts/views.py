from django.shortcuts import render, redirect
from django.views import View
from .forms import RegisterForm, VerifyCodeForm, LoginForm
import random
from django.contrib.auth.mixins import LoginRequiredMixin
from utils import send_otp_code
from .models import OtpCode, User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout


# Create your views here.
class RegisterView(View):
    template_name = "accounts/register.html"
    form_class = RegisterForm

    def get(self, request):
        form = self.form_class()
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            random_code = random.randint(1000, 9999)
            send_otp_code(form.cleaned_data["phone_number"], random_code)
            OtpCode.objects.create(
                phone_number=form.cleaned_data["phone_number"], code=random_code
            )
            request.session["user_register_info"] = {
                "phone_number": form.cleaned_data["phone_number"],
                "email": form.cleaned_data["email"],
                "first_name": form.cleaned_data["first_name"],
                "last_name": form.cleaned_data["last_name"],
                "password": form.cleaned_data["password"],
            }
            messages.success(request, "The OTP code successfully sent", "success")
            return redirect("accounts:verify_code")
        return render(request, self.template_name, {"form": form})


class VerifyCodeView(View):
    template_name = "accounts/verify.html"
    form_class = VerifyCodeForm

    def get(self, request):
        form = self.form_class()
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        user = request.session["user_register_info"]
        code_instance = OtpCode.objects.get(phone_number=user["phone_number"])
        form = self.form_class(request.POST)

        if form.is_valid():
            cd = form.cleaned_data
            if cd["code"] == code_instance.code:
                user_login = User.objects.create_user(
                    user["phone_number"],
                    user["first_name"],
                    user["last_name"],
                    user["email"],
                    user["password"],
                )

                code_instance.delete()
                login(request, user_login)
                messages.success(request, "You registered successfully", "success")
                return redirect("home:home")
            else:
                messages.error(request, "otp code is incorrect", "warning")
                return redirect("accounts:verify_code")
        return render(request, self.template_name, {"form": form})


class LoginView(View):
    template_name = "accounts/login.html"
    form_class = LoginForm

    def get(self, request):
        form = self.form_class()
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            user = authenticate(
                phone_number=cd["phone_number"], password=cd["password"]
            )
            if user is not None:
                login(request, user)
                messages.success(request, "You logged in successfully")
                next_url = request.GET.get("next")
                return redirect(next_url or "home:home")
            messages.error(request, "password or phone_number is wrong", "warning")
        return render(request, self.template_name, {"form": form})


class LogoutView(LoginRequiredMixin, View):
    def get(self, request):
        logout(request)
        messages.success(request, "you logged out successfully", "success")
        return redirect("accounts:login")

