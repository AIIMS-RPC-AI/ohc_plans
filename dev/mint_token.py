# Prints a short-lived access token for the first local superuser (dev only).
#   docker cp dev/mint_token.py care-backend-1:/tmp/mint_token.py
#   TOKEN=$(docker exec -w /app care-backend-1 sh -c 'python manage.py shell < /tmp/mint_token.py' | tail -1)
from rest_framework_simplejwt.tokens import RefreshToken

from care.users.models import User

u = User.objects.filter(is_superuser=True).order_by("id").first()
print(RefreshToken.for_user(u).access_token)  # noqa: T201
