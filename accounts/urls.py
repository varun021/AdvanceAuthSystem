from django.urls import path

from accounts.views import (
    SignupView,
    LoginView,
    RefreshTokenView,
    LogoutView,
    LogoutAllView,
    MeView,
    SessionListView,
    RevokeSessionView,
    VerifyEmailView,
    RequestPasswordResetView,
    ResetPasswordView,
)


app_name = "accounts"


urlpatterns = [

    # =====================================================
    # AUTHENTICATION
    # =====================================================

    path("signup/", SignupView.as_view(), name="signup"),

    path("login/", LoginView.as_view(), name="login"),

    path("refresh/", RefreshTokenView.as_view(), name="refresh"),

    path("logout/", LogoutView.as_view(), name="logout"),

    path("logout-all/", LogoutAllView.as_view(), name="logout_all"),


    # =====================================================
    # USER
    # =====================================================

    path("me/", MeView.as_view(), name="me"),


    # =====================================================
    # SESSION MANAGEMENT
    # =====================================================

    path("sessions/", SessionListView.as_view(), name="sessions"),

    path("revoke-session/", RevokeSessionView.as_view(), name="revoke_session"),


    # =====================================================
    # EMAIL VERIFICATION
    # =====================================================

    path("verify-email/", VerifyEmailView.as_view(), name="verify_email"),


    # =====================================================
    # PASSWORD RESET
    # =====================================================

    path("request-password-reset/",RequestPasswordResetView.as_view(),name="request_password_reset"),

    path("reset-password/",ResetPasswordView.as_view(),name="reset_password"),
]
