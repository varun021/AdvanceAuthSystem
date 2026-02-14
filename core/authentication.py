from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken
from rest_framework.exceptions import AuthenticationFailed


class CookieJWTAuthentication(JWTAuthentication):

    def authenticate(self, request):

        # Try header first
        header = self.get_header(request)

        if header is not None:

            raw_token = self.get_raw_token(header)

            if raw_token is not None:

                try:
                    validated_token = self.get_validated_token(raw_token)
                    return self.get_user(validated_token), validated_token

                except InvalidToken:
                    return None  # Don't break request

        # Try cookie
        raw_token = request.COOKIES.get("access_token")

        if raw_token is None:
            return None

        try:

            validated_token = self.get_validated_token(raw_token)

            return self.get_user(validated_token), validated_token

        except InvalidToken:

            # IMPORTANT: return None instead of raising exception
            return None
