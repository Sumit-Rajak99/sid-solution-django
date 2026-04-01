import razorpay
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse

from .models import Register, Product, Order_user


# ================== HOME ==================
def landing(req):
    all_product = Product.objects.all()
    return render(req, 'landing.html', {'all_product': all_product})


def base(req):
    return render(req, 'Base.html')


# ================== REGISTER ==================
def register(req):
    if req.method == "POST":
        name = req.POST.get('name')
        email = req.POST.get('email')
        contact = req.POST.get('contact')
        password = req.POST.get('password')
        age = req.POST.get('age')

        if Register.objects.filter(email=email).exists():
            return render(req, 'register.html', {'x': "Email already exists"})

        Register.objects.create(
            name=name,
            email=email,
            contact=contact,
            password=password,
            age=age
        )
        return redirect('login')

    return render(req, 'register.html')


# ================== LOGIN ==================
def login(req):
    if req.method == "POST":
        email = req.POST.get('email')
        password = req.POST.get('password')

        # Admin login
        if email == "admin@123" and password == "admin123":
            req.session['admin'] = True
            return redirect('dashboard')

        try:
            user = Register.objects.get(email=email)

            if str(password) == str(user.password):
                req.session['user_id'] = user.id
                req.session['user_email'] = user.email
                return redirect('userpanel')
            else:
                return render(req, 'login.html', {'y': "Wrong password"})

        except Register.DoesNotExist:
            return render(req, 'login.html', {'y': "Email not registered"})

    return render(req, 'login.html')


# ================== DASHBOARD ==================
def dashboard(req):
    if not req.session.get('user_id'):
        return redirect('login')

    user = Register.objects.get(id=req.session.get('user_id'))

    return render(req, 'dashboard.html', {'data': user})


# ================== LOGOUT ==================
def logout(req):
    req.session.flush()
    return redirect('login')


# ================== ADD PRODUCT ==================
def add_product(req):
    if req.method == "POST":
        Product.objects.create(
            product_name=req.POST.get('name'),
            price=req.POST.get('price'),
            category=req.POST.get('category'),
            brand=req.POST.get('brand'),
            stock=req.POST.get('stock'),
            product_img=req.FILES.get('image'),
            description=req.POST.get('description'),
            status=req.POST.get('status')
        )

    return render(req, 'dashboard.html')


# ================== USER PANEL ==================
def userpanel(req):
    if not req.session.get('user_id'):
        return redirect('login')

    user = Register.objects.get(id=req.session.get('user_id'))
    return render(req, 'userpanel.html', {'data': user})


# ================== PRODUCT DETAILS ==================
def details(req, id):
    product = get_object_or_404(Product, id=id)
    return render(req, 'detail.html', {'product': product})


# ================== ADD TO CART ==================
def add_to_cart(request, id):
    cart = request.session.get('cart', {})

    if str(id) in cart:
        cart[str(id)] += 1
    else:
        cart[str(id)] = 1

    request.session['cart'] = cart
    request.session.modified = True

    return redirect('user_cart')


# ================== CART PAGE ==================
def user_card(request):
    cart = request.session.get('cart', {})

    products = Product.objects.filter(id__in=cart.keys())

    cart_items = []
    total = 0

    for product in products:
        qty = cart[str(product.id)]
        subtotal = product.price * qty
        total += subtotal

        cart_items.append({
            'product': product,
            'qty': qty,
            'subtotal': subtotal
        })

    return render(request, 'user_cart.html', {
        'cart_items': cart_items,
        'price': total
    })


# ================== PAYMENT ==================
def payment(req):
    if req.method == "POST":

        name = req.POST.get('name')
        email = req.POST.get('email')
        contact = req.POST.get('contact')
        address = req.POST.get('address')
        city = req.POST.get('city')
        pincode = req.POST.get('pincode')

        quantity = int(req.POST.get('quantity'))
        price = int(req.POST.get('amount'))

        total_amount = price * quantity

        if total_amount < 1:
            return HttpResponse("Minimum amount ₹1 hona chahiye")

        amount = int(total_amount * 100)

        client = razorpay.Client(auth=("rzp_test_pr99iascS1WRtU", "UTDIzPGwICnAssu3Q3lk7zUi"))

        payment = client.order.create({
            "amount": amount,
            "currency": "INR",
            "receipt": "receipt#1",
        })

        # Save order
        Order_user.objects.create(
            name=name,
            email=email,
            contact=contact,
            address=address,
            city=city,
            pincode=pincode,
            quantity=quantity,
            payment="online",
            order_id=payment['id'],
            product_name="Your Product",
            amount=total_amount,
            status="pending"
        )

        return render(req, 'detail.html', {
            'payment': payment,
            'amount': amount
        })


# ================== PAYMENT STATUS ==================
def paymentstatus(req):
    if req.method == "POST":
        order_id = req.POST.get('razorpay_order_id')
        payment_id = req.POST.get('razorpay_payment_id')

        try:
            order = Order_user.objects.get(order_id=order_id)

            order.payment_id = payment_id
            order.status = "paid"
            order.save()

            return HttpResponse("Payment Success ✅")

        except Order_user.DoesNotExist:
            return HttpResponse("Order not found ❌")



