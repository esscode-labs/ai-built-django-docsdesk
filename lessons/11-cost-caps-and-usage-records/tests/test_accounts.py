import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError

User = get_user_model()


def test_the_email_is_the_login_and_there_is_no_username():
    assert User.USERNAME_FIELD == "email"
    assert User.REQUIRED_FIELDS == []
    assert User._meta.get_field("email").unique
    assert "username" not in {f.name for f in User._meta.get_fields()}


def test_create_user_needs_an_email_and_normalizes_the_domain(db):
    with pytest.raises(ValueError):
        User.objects.create_user("", password="x" * 12)
    user = User.objects.create_user("Hana@HARBOR.example", password="x" * 12)
    assert user.email == "Hana@harbor.example" and user.check_password("x" * 12)
    assert not user.is_staff and not user.is_superuser


def test_two_users_cannot_share_an_email(db):
    User.objects.create_user("hana@harbor.example", password="x" * 12)
    with pytest.raises(IntegrityError):
        User.objects.create_user("hana@harbor.example", password="y" * 12)


def test_a_superuser_is_staff_and_super_and_login_uses_the_email(client, db):
    boss = User.objects.create_superuser("boss@harbor.example", password="z" * 12)
    assert boss.is_staff and boss.is_superuser
    assert client.login(email="boss@harbor.example", password="z" * 12)
    assert not client.login(username="boss", password="z" * 12)
