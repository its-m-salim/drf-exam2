from rest_framework.permissions import BasePermission



class IsOwnerOrReadonly(BasePermission):

    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user


class IsOrganizer(BasePermission):
    def has_permission(self, request, view):
        return request.user.groups.filter(name = 'Organizer').exists()