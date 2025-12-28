from django.urls import path, include
from . import views

urlpatterns = [
    # 🔐 Auth & Home
    path("", views.home, name="home"),
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path('accounts/', include('allauth.urls')),
    # 📊 Dashboard
    path("dashboard/", views.dashboard, name="dashboard"),
    # path("fraud-check/", views.fraud_check_view, name="fraud_check"),

    # 🤖 AI Features
    path('api/gemini-summary/', views.gemini_summary_view, name='gemini_summary'),
    path("voice-alert/<int:txn_id>/", views.voice_alert, name="voice_alert"),

    # 👤 User Actions
    path("user-profile/<str:customer_id>/", views.user_profile, name="user_profile"),
    path("report-user/", views.report_user, name="report_user")
]
