import uuid
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.utils import timezone


# =========================================================
# USER MANAGER
# =========================================================

class UserManager(BaseUserManager):

    def create_user(self, email, password=None, **extra_fields):

        if not email:
            raise ValueError("Email is required")

        email = self.normalize_email(email)

        user = self.model(email=email, **extra_fields)

        user.set_password(password)

        user.save(using=self._db)

        return user


    def create_superuser(self, email, password=None, **extra_fields):

        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("is_verified", True)

        return self.create_user(email, password, **extra_fields)



# =========================================================
# USER MODEL
# =========================================================

class User(AbstractBaseUser, PermissionsMixin):

    # Primary identity
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    email = models.EmailField(unique=True, db_index=True)

    first_name = models.CharField(max_length=150)

    last_name = models.CharField(max_length=150)

    # Role-based access
    role = models.CharField(
        max_length=50,
        choices=(
            ("admin", "Admin"),
            ("manager", "Manager"),
            ("user", "User"),
        ),
        default="user",
        db_index=True
    )

    # Verification
    is_verified = models.BooleanField(default=False)

    email_verified_at = models.DateTimeField(null=True, blank=True)

    # Status
    is_active = models.BooleanField(default=True)

    is_staff = models.BooleanField(default=False)

    is_online = models.BooleanField(default=False)

    last_seen = models.DateTimeField(null=True, blank=True)

    last_login = models.DateTimeField(null=True, blank=True)

    # Security tracking
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)

    failed_login_attempts = models.IntegerField(default=0)

    account_locked_until = models.DateTimeField(null=True, blank=True)

    password_changed_at = models.DateTimeField(null=True, blank=True)

    # Password reset
    password_reset_token = models.UUIDField(null=True, blank=True)

    password_reset_expires = models.DateTimeField(null=True, blank=True)

    # Email verification
    email_verification_token = models.UUIDField(null=True, blank=True)

    email_verification_expires = models.DateTimeField(null=True, blank=True)

    # 2FA
    is_2fa_enabled = models.BooleanField(default=False)

    twofa_secret = models.CharField(max_length=255, null=True, blank=True)

    # Profile
    profile_picture = models.URLField(null=True, blank=True)

    phone_number = models.CharField(max_length=20, null=True, blank=True)

    timezone = models.CharField(max_length=50, default="UTC")

    locale = models.CharField(max_length=20, default="en")

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    updated_at = models.DateTimeField(auto_now=True)


    USERNAME_FIELD = "email"

    REQUIRED_FIELDS = []


    objects = UserManager()


    def __str__(self):
        return self.email



# =========================================================
# USER SESSION MODEL (DEVICE TRACKING)
# =========================================================

class UserSession(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="sessions",
        db_index=True
    )

    # JWT refresh token identifier (jti)
    jti = models.UUIDField(unique=True, db_index=True)

    refresh_token = models.TextField()

    # Device info
    device_type = models.CharField(max_length=50)

    device_name = models.CharField(max_length=255)

    browser = models.CharField(max_length=255)

    os = models.CharField(max_length=255)

    ip_address = models.GenericIPAddressField(db_index=True)

    user_agent = models.TextField()

    location = models.CharField(max_length=255, null=True, blank=True)

    # Session state
    is_active = models.BooleanField(default=True)

    revoked = models.BooleanField(default=False)

    revoked_at = models.DateTimeField(null=True, blank=True)

    # timestamps
    created_at = models.DateTimeField(auto_now_add=True)

    last_activity = models.DateTimeField(auto_now=True)

    expires_at = models.DateTimeField()

    class Meta:

        db_table = "user_sessions"

        indexes = [
            models.Index(fields=["user", "is_active"]),
            models.Index(fields=["jti"]),
        ]



# =========================================================
# LOGIN ACTIVITY MODEL (AUDIT LOG)
# =========================================================

class LoginActivity(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="login_activities",
        null=True,
        blank=True
    )

    email = models.EmailField()

    ip_address = models.GenericIPAddressField(db_index=True)

    user_agent = models.TextField()

    device_type = models.CharField(max_length=50)

    browser = models.CharField(max_length=255)

    os = models.CharField(max_length=255)

    location = models.CharField(max_length=255, null=True, blank=True)

    status = models.CharField(
        max_length=20,
        choices=(
            ("success", "Success"),
            ("failed", "Failed"),
            ("locked", "Locked"),
        ),
        db_index=True
    )

    failure_reason = models.CharField(max_length=255, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:

        db_table = "login_activities"

        indexes = [
            models.Index(fields=["email"]),
            models.Index(fields=["created_at"]),
        ]



# =========================================================
# GENERAL AUDIT LOG (ALL USER ACTIONS)
# =========================================================

class AuditLog(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    action = models.CharField(max_length=255)

    resource = models.CharField(max_length=255)

    resource_id = models.CharField(max_length=255, null=True, blank=True)

    ip_address = models.GenericIPAddressField()

    user_agent = models.TextField()

    metadata = models.JSONField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:

        db_table = "audit_logs"

        indexes = [
            models.Index(fields=["user"]),
            models.Index(fields=["action"]),
            models.Index(fields=["created_at"]),
        ]
