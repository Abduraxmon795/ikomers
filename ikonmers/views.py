from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render

from .cart import Cart
from .models import Order, Product


def home(request):
    products = Product.objects.filter(stock__gt=0)

    query = request.GET.get("q")
    if query:
        products = products.filter(name__icontains=query)

    min_price = request.GET.get("min_price")
    max_price = request.GET.get("max_price")
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)

    return render(
        request,
        "index.html",
        {
            "products": products,
            "query": query,
        },
    )


def register_view(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("home")
    return render(
        request,
        "auth.html",
        {"form": UserCreationForm(), "title": "Ro'yxatdan o'tish"},
    )


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("home")
    return render(
        request,
        "auth.html",
        {"form": AuthenticationForm(), "title": "Kirish"},
    )


def logout_view(request):
    logout(request)
    return redirect("home")


def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    current_quantity = cart.cart.get(str(product_id), {}).get("quantity", 0)

    if current_quantity < product.stock:
        cart.add(product=product, quantity=1)
    else:
        messages.warning(request, "Omborda boshqa mahsulot qolmadi!")

    return redirect("cart_detail")


def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    return redirect("cart_detail")


def cart_update(request, product_id, action):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)

    if action == "add":
        current_quantity = cart.cart.get(str(product_id), {}).get("quantity", 0)
        if current_quantity < product.stock:
            cart.add(product=product, quantity=1)
        else:
            messages.warning(request, "Omborda boshqa mahsulot qolmadi!")
    elif action == "remove":
        cart.add(product=product, quantity=-1)

    return redirect("cart_detail")


def cart_detail(request):
    cart = Cart(request)
    return render(request, "cart.html", {"cart": cart})


def checkout(request):
    cart = Cart(request)

    if request.method == "POST":
        name = request.POST.get("full_name")
        phone = request.POST.get("phone")
        address = request.POST.get("address")
        total = cart.get_total_price()

        if name and phone and address:
            order = Order.objects.create(
                user=request.user if request.user.is_authenticated else None,
                full_name=name,
                phone=phone,
                address=address,
                total_price=total,
            )
            cart.clear()
            return render(request, "success.html", {"order": order})

        return render(
            request,
            "checkout.html",
            {
                "cart": cart,
                "error": "Iltimos, barcha maydonlarni to'ldiring!",
            },
        )

    return render(request, "checkout.html", {"cart": cart})


@login_required
def profile(request):
    orders = Order.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "profile.html", {"orders": orders})
