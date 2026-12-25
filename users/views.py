from django.contrib.auth import login as auth_login
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from .models import Product
from .utils import fetch_product_image


ADMIN_USERNAME = "dhanush"
ADMIN_PASSWORD = "dhanush789"   # change this


# 1. LOGIN
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            request.session["role"] = "admin"
            request.session["username"] = username
            return redirect("admin_page")

        user = authenticate(request, username=username, password=password)

        if user:
            auth_login(request, user)
            request.session["role"] = "user"
            request.session["username"] = user.username
            return redirect("user_page")

        messages.error(request, "Invalid username or password")

    return render(request, "login.html")


# 2. LOGOUT
def logout_view(request):
    request.session.flush()
    return redirect("login")


# 3. REGISTER
def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        if not username or not password:
            messages.error(request, "Please fill all fields")
        elif User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
        else:
            user = User.objects.create_user(username=username, password=password)
            auth_login(request, user)
            request.session["role"] = "user"
            request.session["username"] = username
            return redirect("user_page")

    return render(request, "register.html")


# 4. ADMIN PAGE
def admin_page(request):
    if request.session.get("role") != "admin":
        return redirect("login")

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        category = request.POST.get("category", "").strip()
        price = request.POST.get("price")
        stock = request.POST.get("stock")

        if not all([name, category, price, stock]):
            messages.error(request, "Please fill all fields")
            return redirect("admin_page")

        Product.objects.create(
            name=name,
            category=category,
            price=price,
            stock=stock,
            image_url=fetch_product_image(name, category)
        )

        messages.success(request, "Product added successfully")
        return redirect("admin_page")

    return render(request, "admin_page.html",
                  {"products": Product.objects.all()})


# 5. DELETE PRODUCT
def delete_product(request, id):
    if request.session.get("role") == "admin" and request.method == "POST":
        get_object_or_404(Product, id=id).delete()

    return redirect("admin_page")


# 6. CUSTOMER PAGE
def user_page(request):
    if request.session.get("role") not in ("user", "admin"):
        return redirect("login")

    search_text = request.GET.get("q", "").strip()
    products = Product.objects.filter(name__icontains=search_text)

    return render(request, "user_page.html",
                  {"products": products, "search_text": search_text})


# 7. ADD TO CART
def add_to_cart(request, id):
    if request.session.get("role") not in ("user", "admin"):
        return redirect("login")

    if request.method == "POST":
        product = get_object_or_404(Product, id=id)
        cart = request.session.get("cart", {})
        product_id = str(product.id)
        quantity = cart.get(product_id, 0)

        if quantity < product.stock:
            cart[product_id] = quantity + 1
            request.session["cart"] = cart
            messages.success(request, f"{product.name} added to your cart.")
        else:
            messages.error(request, "No more stock is available.")

        return redirect("cart")

    return redirect("user_page")


# 8. CART VIEW
def cart_view(request):
    if request.session.get("role") not in ("user", "admin"):
        return redirect("login")

    cart = request.session.get("cart", {})
    cart_items = []
    total = 0

    for product_id, quantity in list(cart.items()):
        product = Product.objects.filter(id=product_id).first()

        if product is None:   # product was deleted
            del cart[product_id]
            request.session["cart"] = cart
            continue

        subtotal = product.price * quantity
        total += subtotal
        cart_items.append({
            "product": product,
            "quantity": quantity,
            "subtotal": subtotal
        })

    return render(request, "cart.html",
                  {"cart_items": cart_items, "total": total})


# 9. CHATBOT
def chat(request):
    if request.session.get("role") not in ("user", "admin"):
        return JsonResponse({"reply": "Please log in first."}, status=403)

    question = request.POST.get("message", "").strip().lower()
    products = Product.objects.all()

    found = [p for p in products
             if p.name.lower() in question or p.category.lower() in question]

    if found:
        reply = ", ".join(
            f"{p.name}: Rs.{p.price}, " +
            (f"{p.stock} in stock" if p.stock > 0 else "out of stock")
            for p in found
        )
    elif any(word in question for word in ("product", "list", "available")):
        names = [p.name for p in products if p.stock > 0]
        reply = "Available: " + ", ".join(names) if names else "No products in stock."
    elif "hello" in question:
        reply = "Hello! Ask me about a product's price or stock."
    else:
        reply = "Sorry, I didn't understand. Try a product name."

    return JsonResponse({"reply": reply})