from django.shortcuts import render
from django.views import View
from .models import Product, Category
from orders.forms import CartAddForm
from django.db.models import Q
from django.core.paginator import Paginator


# Create your views here.


class ProductListView(View):
    def get(self, request, category_slug=None):
        products = Product.objects.all().filter(available=True)
        categories = Category.objects.all().filter(is_sub=False)
        if category_slug:
            category = Category.objects.get(slug=category_slug)
            products = products.filter(category=category)
        paginator = Paginator(products, 8)
        page_num = request.GET.get('page')
        page_obj = paginator.get_page(page_num)
        pages = paginator.get_elided_page_range(page_obj.number, on_each_side=2, on_ends=1)
        return render(
            request, "home/index.html", {"page_obj": page_obj,
                                         'pages': pages, "categories": categories}
        )


class ProductSearchView(View):
    def get(self, request):
        q = request.GET.get("q")

        products = Product.objects.filter(available=True).filter(
            Q(name__icontains=q) |
            Q(description__icontains=q) |
            Q(category__name__icontains=q)
        ).distinct() if q else Product.objects.none()

        categories = Category.objects.filter(is_sub=False)

        paginator = Paginator(products, 8)
        page_obj = paginator.get_page(request.GET.get('page'))

        pages = paginator.get_elided_page_range(
            page_obj.number,
            on_each_side=2,
            on_ends=1
        )

        return render(request, 'home/index.html', {
            "page_obj": page_obj,
            "pages": pages,
            "categories": categories,
            "q": q,
        })


class ProductDetailView(View):
    form_class = CartAddForm

    def get(self, request, slug):
        form = self.form_class()
        product = Product.objects.get(slug=slug)
        return render(request, "home/details.html", {"product": product, 'form': form})
