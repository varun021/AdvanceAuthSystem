import uuid
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken
from accounts.models import UserSession, LoginActivity


class AuthService:

    @staticmethod
    def create_tokens(user):

        refresh = RefreshToken.for_user(user)

        refresh["jti"] = str(uuid.uuid4())

        access_token = str(refresh.access_token)

        refresh_token = str(refresh)

        return access_token, refresh_token, refresh["jti"]


    @staticmethod
    def create_session(user, request, refresh_token, jti):

        user_agent = request.META.get("HTTP_USER_AGENT", "")

        ip = request.META.get("REMOTE_ADDR")

        session = UserSession.objects.create(

            user=user,
            jti=jti,
            refresh_token=refresh_token,
            device_type="web",
            device_name="unknown",
            browser="unknown",
            os="unknown",
            ip_address=ip,
            user_agent=user_agent,
            expires_at=timezone.now() + timezone.timedelta(days=7),
        )

        return session


    @staticmethod
    def log_login(user, request, status="success", reason=None):

        LoginActivity.objects.create(
            user=user,
            email=user.email,
            ip_address=request.META.get("REMOTE_ADDR"),
            user_agent=request.META.get("HTTP_USER_AGENT"),
            device_type="web",
            browser="unknown",
            os="unknown",
            status=status,
            failure_reason=reason,
        )
