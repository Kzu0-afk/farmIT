from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsOwnerOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj) -> bool:
        if request.method in SAFE_METHODS:
            return True
        farmer_profile = getattr(request.user, 'farmer_profile', None)
        return farmer_profile is not None and obj.farmer_id == farmer_profile.id


