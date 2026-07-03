"""here we define what each role can do, so views and templates will not have to re invent the checks

Roles:
  Owner: a Django superuser with full access including the built in /admin/ site.
  Employee: member of the "Employees" group; uses only our custom store panel.
  Customer: a logged-in user with no group.
  Guest: anonymous.
"""

EMPLOYEES_GROUP = "Employees"


def is_owner(user):
    """The owner is a superuser (also the only role allowed into Django's /admin/)."""
    return user.is_authenticated and user.is_superuser


def is_employee(user):
    """employees (powerusers) belong to the Employees group"""
    return user.is_authenticated and user.groups.filter(name=EMPLOYEES_GROUP).exists()


def is_staff_member(user):
    """owner or employees which are the only ones allowed into our custom store admin panel"""
    return is_owner(user) or is_employee(user)


def can_edit_game(user, game):
    """the owner can edit any game while an employee can edit only the games they created"""
    if is_owner(user):
        return True
    return is_employee(user) and game.created_by_id == user.id
