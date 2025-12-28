from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import Transaction
from .fraud_engine import analyze_transaction
import random, string
from .fraud_engine import analyze_fraud, generate_voice_alert
from django.http import JsonResponse
from .models import Transaction
from django.views.decorators.csrf import csrf_exempt


print(">>> LOADING web.views <<<")
# -------------------------
# MAIN DASHBOARD
# -------------------------
# def fraud_check_view(request):
#     transactions = Transaction.objects.all().order_by("-id")

#     avg_risk = (
#         sum(t.risk_score for t in transactions) / transactions.count()
#         if transactions.exists()
#         else 0
#     )

    # return render(
    #     request,
    #     "web/dashboard.html",
    #     {
    #         "transactions": transactions,
    #         "avg_risk": round(avg_risk, 2),
    #     },
    # )


import google.generativeai as genai
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

# Configure the API key here
genai.configure(api_key="AIzaSyAzjx3WuS9ilwYo6HLmLi-tM35ABYm4RX8")

@csrf_exempt
def gemini_summary_view(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            txn_data = data.get('transaction_data')

            # Initialize the model
            model = genai.GenerativeModel('gemini-1.5-flash')
            
            prompt = f"""
            You are a fraud analyst. Analyze this transaction data and provide a 
            concise risk assessment (1-2 sentences): {txn_data}
            """
            
            response = model.generate_content(prompt)
            
            return JsonResponse({'analysis': response.text})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'error': 'Invalid request'}, status=400)



# -------------------------
# VOICE ASSISTANT
# -------------------------
def voice_alert(request, txn_id):
    txn = Transaction.objects.get(id=txn_id)
    generate_voice_alert(txn.explanation)
    return JsonResponse({"status": "voice_generated"})


# -------------------------
# USER PROFILE
# -------------------------
def user_profile(request, customer_id):
    txns = Transaction.objects.filter(customer_id=customer_id)

    profile = {
        "customer_id": customer_id,
        "location": txns.first().country if txns.exists() else "Unknown",
        "personal_risk": round(
            sum(t.risk_score for t in txns) / txns.count(), 2
        ) if txns.exists() else 0,
        "transactions": [
            {
                "transaction_id": t.transaction_id,
                "amount": t.amount,
                "risk_score": t.risk_score,
                "status": "Fraud" if t.fraud_flag else "Safe",
            }
            for t in txns
        ],
    }

    return JsonResponse(profile)


# -------------------------
# REPORT USER
# -------------------------

@csrf_exempt
def report_user(request):
    data = json.loads(request.body)

    UserReport.objects.create(
        customer_id=data["customer_id"],
        reason=data["reason"],
        custom_reason=data.get("custom_reason", ""),
    )

    return JsonResponse({"status": "reported"})


# Home
def home(request):
    return render(request, "web/home.html")


# Register
def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        if User.objects.filter(username=username).exists():
            return render(request, "web/register.html", {"error": "Username exists"})

        User.objects.create_user(username=username, password=password)
        return redirect("login")

    return render(request, "web/register.html")


# Login
def login_view(request):
    if request.method == "POST":
        user = authenticate(
            request,
            username=request.POST.get("username"),
            password=request.POST.get("password")
        )
        if user:
            login(request, user)
            return redirect("dashboard")

        return render(request, "web/login.html", {"error": "Invalid credentials"})

    return render(request, "web/login.html")


# Logout
def logout_view(request):
    logout(request)
    return redirect("home")


# Dashboard (DJANGO ONLY)
@login_required
def dashboard(request):
    if request.method == "POST":

        transaction_id = "TXN" + "".join(random.choices(string.digits, k=6))
        customer_id = random.choice(["CUST1001", "CUST1002", "CUST1003"])

        amount = round(random.uniform(100, 80000), 2)
        country = random.choice(["IN", "US", "AE"])

        result = analyze_transaction(
            user=request.user,
            amount=amount,
            country=country,
            customer_id=customer_id
        )

        Transaction.objects.create(
            user=request.user,
            transaction_id=transaction_id,
            customer_id=customer_id,
            amount=amount,
            country=country,
            risk_score=result["risk_score"],
            fraud_flag=result["fraud_flag"],
            explanation=", ".join(result["explanation"])
        )

    transactions = Transaction.objects.filter(user=request.user).order_by("-created_at")
    avg_risk = round(sum(t.risk_score for t in transactions) / len(transactions), 2) if transactions else 0

    return render(request, "web/dashboard.html", {
        "transactions": transactions,
        "avg_risk": avg_risk
    })

# def fraud_check_view(request):
#     transactions = Transaction.objects.all().order_by("-id")

#     avg_risk = (
#         sum(t.risk_score for t in transactions) / transactions.count()
#         if transactions.exists()
#         else 0
#     )

#     return render(
#         request,
#         "web/dashboard.html",   # make sure template name matches
#         {
#             "transactions": transactions,
#             "avg_risk": round(avg_risk, 2),
#         }
#     )


# def gemini_summary(request, txn_id):
#     txn = Transaction.objects.get(id=txn_id)

#     data = {
#         "transaction_id": txn.transaction_id,
#         "amount": txn.amount,
#         "country": txn.country,
#         "device": txn.device_id,
#         "risk_score": txn.risk_score,
#         "customer_id": txn.customer_id,
#     }

#     result = analyze_fraud(data)
#     return JsonResponse(result)


# def voice_alert(request, txn_id):
#     txn = Transaction.objects.get(id=txn_id)

#     generate_voice_alert(txn.explanation)

#     return JsonResponse({"status": "voice_generated"})

# @csrf_exempt
# def report_user(request):
#     data = json.loads(request.body)

#     UserReport.objects.create(
#         customer_id=data["customer_id"],
#         reason=data["reason"],
#         custom_reason=data.get("custom_reason", "")
#     )

#     return JsonResponse({"status": "reported"})

# def user_profile(request, customer_id):
#     txns = Transaction.objects.filter(customer_id=customer_id)

#     profile = {
#         "customer_id": customer_id,
#         "location": txns.first().country if txns else "Unknown",
#         "personal_risk": round(
#             sum(t.risk_score for t in txns) / txns.count(), 2
#         ) if txns.exists() else 0,
#         "transactions": [
#             {
#                 "id": t.transaction_id,
#                 "amount": t.amount,
#                 "risk": t.risk_score,
#                 "status": t.fraud_flag
#             } for t in txns
#         ]
#     }

#     return JsonResponse(profile)
