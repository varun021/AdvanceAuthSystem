from django_redis import get_redis_connection


class PresenceService:

    TIMEOUT = 60  # seconds

    @staticmethod
    def set_user_online(user_id):

        redis_conn = get_redis_connection("default")

        key = f"user:{user_id}:online"

        redis_conn.set(key, "1", ex=PresenceService.TIMEOUT)


    @staticmethod
    def is_user_online(user_id):

        redis_conn = get_redis_connection("default")

        key = f"user:{user_id}:online"

        return redis_conn.exists(key) == 1


    @staticmethod
    def set_user_offline(user_id):

        redis_conn = get_redis_connection("default")

        key = f"user:{user_id}:online"

        redis_conn.delete(key)
