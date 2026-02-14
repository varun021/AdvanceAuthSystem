from django.utils import timezone
from core.presence_service import PresenceService


class UpdateLastSeenMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        response = self.get_response(request)

        user = getattr(request, "user", None)

        if user and user.is_authenticated:

            # Update database last_seen
            user.last_seen = timezone.now()
            user.save(update_fields=["last_seen"])

            # Update Memurai presence
            PresenceService.set_user_online(user.id)

        return response
