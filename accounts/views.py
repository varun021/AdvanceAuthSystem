import uuid
from django.utils import timezone
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated

from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import User, UserSession
from accounts.serializers import SignupSerializer
from accounts.services.auth_service import AuthService
from core.presence_service import PresenceService


# =========================================================
# SIGNUP VIEW
# =========================================================

class SignupView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        serializer = SignupSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        user = serializer.save()

        # generate email verification token
        user.email_verification_token = uuid.uuid4()
        user.email_verification_expires = timezone.now() + timezone.timedelta(hours=24)
        user.save()

        # create session & tokens
        access_token, refresh_token, jti = AuthService.create_tokens(user)

        AuthService.create_session(
            user=user,
            request=request,
            refresh_token=refresh_token,
            jti=jti
        )

        AuthService.log_login(user, request, "success")

        response = Response({
            "message": "Signup successful",
            "email_verification_required": True
        })

        response.set_cookie(
            "access_token",
            access_token,
            httponly=True,
            secure=True,
            samesite="None"
        )

        response.set_cookie(
            "refresh_token",
            refresh_token,
            httponly=True,
            secure=True,
            samesite="None"
        )

        return response


# =========================================================
# LOGIN VIEW
# =========================================================

class LoginView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        email = request.data.get("email")
        password = request.data.get("password")

        user = authenticate(email=email, password=password)

        if not user:

            AuthService.log_login(
                user=None,
                request=request,
                status="failed",
                reason="Invalid credentials"
            )

            return Response({"error": "Invalid credentials"}, status=401)

        if user.account_locked_until and user.account_locked_until > timezone.now():
            return Response({"error": "Account locked"}, status=403)

        access_token, refresh_token, jti = AuthService.create_tokens(user)

        AuthService.create_session(
            user=user,
            request=request,
            refresh_token=refresh_token,
            jti=jti
        )

        user.last_login = timezone.now()
        user.last_login_ip = request.META.get("REMOTE_ADDR")
        user.failed_login_attempts = 0
        user.is_online = True
        user.last_seen = timezone.now()
        user.save()

        AuthService.log_login(user, request, "success")

        response = Response({
            "message": "Login successful"
        })

        response.set_cookie(
            "access_token",
            access_token,
            httponly=True,
            secure=True,
            samesite="None"
        )

        response.set_cookie(
            "refresh_token",
            refresh_token,
            httponly=True,
            secure=True,
            samesite="None"
        )

        return response


# =========================================================
# REFRESH TOKEN VIEW
# =========================================================

class RefreshTokenView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        refresh_token = request.COOKIES.get("refresh_token")

        if not refresh_token:
            return Response({"error": "Refresh token missing"}, status=401)

        try:

            refresh = RefreshToken(refresh_token)

            access_token = str(refresh.access_token)

            response = Response({
                "message": "Token refreshed"
            })

            response.set_cookie(
                "access_token",
                access_token,
                httponly=True,
                secure=True,
                samesite="None"
            )

            return response

        except Exception:
            return Response({"error": "Invalid refresh token"}, status=401)


# =========================================================
# LOGOUT CURRENT SESSION
# =========================================================

class LogoutView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        refresh_token = request.COOKIES.get("refresh_token")

        if refresh_token:

            try:

                token = RefreshToken(refresh_token)

                jti = token["jti"]

                token.blacklist()

                UserSession.objects.filter(
                    jti=jti
                ).update(
                    revoked=True,
                    revoked_at=timezone.now(),
                    is_active=False
                )

            except:
                pass

        request.user.is_online = False
        request.user.save()

        response = Response({"message": "Logged out successfully"})

        response.delete_cookie("access_token")
        response.delete_cookie("refresh_token")

        return response


# =========================================================
# LOGOUT ALL DEVICES
# =========================================================

class LogoutAllView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        sessions = UserSession.objects.filter(
            user=request.user,
            is_active=True
        )

        for session in sessions:

            try:
                token = RefreshToken(session.refresh_token)
                token.blacklist()
            except:
                pass

        sessions.update(
            revoked=True,
            revoked_at=timezone.now(),
            is_active=False
        )

        request.user.is_online = False
        request.user.save()

        response = Response({"message": "Logged out from all devices"})

        response.delete_cookie("access_token")
        response.delete_cookie("refresh_token")

        return response


# =========================================================
# CURRENT USER VIEW
# =========================================================

# class MeView(APIView):

#     permission_classes = [IsAuthenticated]

#     def get(self, request):

#         user = request.user

#         return Response({
#             "id": str(user.id),
#             "email": user.email,
#             "first_name": user.first_name,
#             "last_name": user.last_name,
#             "role": user.role,
#             "is_verified": user.is_verified,
#             "is_online": user.is_online,
#             "last_seen": user.last_seen,
#         })

class MeView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user

        is_online = PresenceService.is_user_online(user.id)

        return Response({
            "id": str(user.id),
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "role": user.role,
            "is_verified": user.is_verified,
            "is_online": is_online,
            "last_seen": user.last_seen,
        })


# =========================================================
# LIST SESSIONS
# =========================================================

class SessionListView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        sessions = UserSession.objects.filter(
            user=request.user,
            is_active=True
        )

        data = []

        for s in sessions:

            data.append({
                "session_id": str(s.id),
                "device": s.device_name,
                "browser": s.browser,
                "ip": s.ip_address,
                "created_at": s.created_at,
                "last_activity": s.last_activity,
            })

        return Response(data)


# =========================================================
# REVOKE SESSION
# =========================================================

class RevokeSessionView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        session_id = request.data.get("session_id")

        try:

            session = UserSession.objects.get(
                id=session_id,
                user=request.user
            )

            token = RefreshToken(session.refresh_token)

            token.blacklist()

            session.revoked = True
            session.revoked_at = timezone.now()
            session.is_active = False
            session.save()

            return Response({"message": "Session revoked"})

        except UserSession.DoesNotExist:
            return Response({"error": "Session not found"}, status=404)


# =========================================================
# EMAIL VERIFY
# =========================================================

class VerifyEmailView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        token = request.data.get("token")

        try:

            user = User.objects.get(
                email_verification_token=token
            )

            if user.email_verification_expires < timezone.now():
                return Response({"error": "Token expired"}, status=400)

            user.is_verified = True
            user.email_verification_token = None
            user.save()

            return Response({"message": "Email verified"})

        except User.DoesNotExist:
            return Response({"error": "Invalid token"}, status=400)


# =========================================================
# REQUEST PASSWORD RESET
# =========================================================

class RequestPasswordResetView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        email = request.data.get("email")

        try:

            user = User.objects.get(email=email)

            user.password_reset_token = uuid.uuid4()

            user.password_reset_expires = timezone.now() + timezone.timedelta(hours=1)

            user.save()

            return Response({
                "message": "Password reset token generated",
                "token": str(user.password_reset_token)
            })

        except User.DoesNotExist:
            return Response({"message": "If email exists, reset link sent"})
        

# =========================================================
# RESET PASSWORD
# =========================================================

class ResetPasswordView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        token = request.data.get("token")
        password = request.data.get("password")

        try:

            user = User.objects.get(
                password_reset_token=token
            )

            if user.password_reset_expires < timezone.now():
                return Response({"error": "Token expired"}, status=400)

            validate_password(password)

            user.set_password(password)

            user.password_reset_token = None

            user.password_changed_at = timezone.now()

            user.save()

            return Response({"message": "Password reset successful"})

        except User.DoesNotExist:
            return Response({"error": "Invalid token"}, status=400)
