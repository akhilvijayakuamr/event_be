from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, AuthenticationFailed


def get_user_from_token(token):
    try:
        validated_token = JWTAuthentication().get_validated_token(token)
        user_id = validated_token["user_id"]
        return user_id
    except (AuthenticationFailed, InvalidToken) as e:
        raise InvalidToken("Invalid or expired token.")