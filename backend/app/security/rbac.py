from typing import List, Union
from fastapi import Depends
from backend.app.core.exceptions import ForbiddenException
from backend.app.security.permissions import Permission, has_permission
from backend.app.models.user import User

class RoleChecker:
    def __init__(self, allowed_roles: List[str]):
        self.allowed_roles = allowed_roles

    def __call__(self, user: User) -> User:
        if user.role_name not in self.allowed_roles and "SYSTEM_ADMIN" not in user.role_name:
            raise ForbiddenException(
                f"Access requires one of the following roles: {self.allowed_roles}. Your role is '{user.role_name}'."
            )
        return user

class PermissionChecker:
    def __init__(self, required_permission: Permission):
        self.required_permission = required_permission

    def __call__(self, user: User) -> User:
        if not has_permission(user.role_name, self.required_permission) and user.role_name != "SYSTEM_ADMIN":
            raise ForbiddenException(
                f"Access requires permission '{self.required_permission.value}'. Your role '{user.role_name}' does not have this permission."
            )
        return user

def require_role(roles: List[str]):
    return RoleChecker(roles)

def require_permission(perm: Permission):
    return PermissionChecker(perm)
