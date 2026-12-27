import datetime
import json

import requests
from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from .cart import Cart
from home.models import Product
from .forms import CartAddForm, CouponAddForm
from .models import Order, OrderItem, Coupon
from django.contrib.auth.mixins import LoginRequiredMixin


# Create your views here.


class CartView(View):
    def get(self, request):
        cart = Cart(request)
        return render(request, "orders/cart.html", {"cart": cart})


class CartAddView(View):
    def post(self, request, product_id):
        cart = Cart(request)
        product = get_object_or_404(Product, id=product_id)
        form = CartAddForm(request.POST)
        if form.is_valid():
            cart.add(product, quantity=form.cleaned_data["quantity"])
        return redirect("orders:cart")


class CartRemoveView(View):
    def get(self, request, product_id):
        cart = Cart(request)
        product = get_object_or_404(Product, id=product_id)
        cart.remove(product)
        return redirect("orders:cart")


class OrderDetailsView(LoginRequiredMixin, View):
    form_class = CouponAddForm

    def get(self, request, order_id):
        form = self.form_class()
        order = get_object_or_404(Order, id=order_id)
        return render(request, "orders/details.html", {"order": order, 'form': form})


class OrderCreateView(LoginRequiredMixin, View):
    def get(self, request):
        cart = Cart(request)
        order = Order.objects.create(user=request.user)
        for item in cart:
            OrderItem.objects.create(
                order=order,
                product=item["product"],
                price=item["price"],
                quantity=item["quantity"],
            )
        cart.clear()
        return redirect("orders:order_details", order_id=order.id)


class CouponApplyView(LoginRequiredMixin, View):
    form_class = CouponAddForm

    def post(self, request, order_id):
        now = datetime.datetime.now()
        form = CouponAddForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data["code"]
            try:
                coupon = Coupon.objects.get(code=code, active=True, valid_to__gte=now, valid_from__lte=now)
            except Coupon.DoesNotExist:
                messages.error(request, "Coupon does not exist", 'danger')
                return redirect("orders:order_details", order_id=order_id)
            order = Order.objects.get(id=order_id)
            order.discount = coupon.discount
            order.save()
        return redirect("orders:order_details", order_id=order_id)


class CouponListView(LoginRequiredMixin, View):
    def get(self, request):
        coupons = Coupon.objects.filter(active=True, valid_to__gte=datetime.datetime.now(),
                                        valid_from__lte=datetime.datetime.now())
        return render(request, 'orders/coupons.html', {'coupons': coupons})


MERCHANT = "XXXXXXXXXXXXXXXX"
ZP_API_REQUEST = "https://api.zarinpal.com/pg/v4/pay"
ZP_API_VERIFY = "https://api.zarinpal.com/pg/v4/verify"
ZP_API_STARTPAY = "https://api.zarinpal.com/pg/v4/pay"
description = "description"
CallBackURL = "http://127.0.0.1:8000/orders/verify"


class OrderPayView(LoginRequiredMixin, View):
    def get(self, request, order_id):
        order = Order.objects.get(id=order_id)
        request.session['order_pay'] = {
            'order_id': order.id,
        }

        req_data = {
            'merchant_id': MERCHANT,
            'amount': order.get_total_price(),
            'callback_url': CallBackURL,
            'description': description,
            'metadata': {'mobile': request.user.phone_number, 'email': request.user.email},
        }
        req_headers = {
            'content-type': 'application/json',
            'accept': 'application/json',
        }

        req = requests.post(url=ZP_API_REQUEST, data=json.dumps(req_data), headers=req_headers)
        authority = req.json()['data']['authority']
        if len(req.json()['errors']) == 0:
            return redirect(ZP_API_STARTPAY.format(authority=authority))
        else:
            e_code = req.json()['errors']['code']
            e_message = req.json()['errors']['message']
            return HttpResponse(f'Error code: {e_code} - {e_message}')


class OrderVerifyView(LoginRequiredMixin, View):
    def get(self, request):
        order_id = request.session['order_pay']['order_id']
        order = Order.objects.get(id=int(order_id))
        t_status = request.GET.get('Status')
        t_authority = request.GET['Authority']
        if t_status == 'OK':
            req_header = {'accept': 'application/json', 'content-type': 'application/json'}

            req_data = {
                'merchant_id': MERCHANT,
                'amount': order.get_total_price(),
                'authority': t_authority,
            }

            req = requests.post(url=ZP_API_VERIFY, data=json.dumps(req_data), headers=req_header)
            if len(req.json()['errors']) == 0:
                t_status = req.json()['data']['code']
                if t_status == 100:
                    order.paid = True
                    order.save()
                    return HttpResponse('Transaction submitted successfully\nReference: {}'.format(
                        req.json()['data']['message']
                    ))
                elif t_status == 101:
                    return HttpResponse('Transaction submitted : {}'.format(
                        req.json()['data']['message']
                    ))
                else:
                    return HttpResponse('Transaction failed : {}'.format(req.json()['data']['message']))

            else:
                e_code = req.json()['errors']['code']
                e_message = req.json()['errors']['message']
                return HttpResponse(f'Error code: {e_code} - {e_message}')
        else:
            return HttpResponse('Transaction Failed')
