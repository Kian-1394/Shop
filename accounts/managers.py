from django.contrib.auth.models import BaseUserManager


class UserManager(BaseUserManager):
    def create_user(self, phone_number, first_name, last_name, email, password):
        if not phone_number:
            raise ValueError("phone number must be set")
        if not email:
            raise ValueError("email must be set")
        if not first_name:
            raise ValueError("first_name must be set")
        if not last_name:
            raise ValueError("last_name must be set")
        user = self.model(
            phone_number=phone_number,
            first_name=first_name,
            last_name=last_name,
            email=self.normalize_email(email),
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number, first_name, last_name, email, password):
        user = self.create_user(
            phone_number=phone_number,
            first_name=first_name,
            last_name=last_name,
            email=email,
            password=password,
        )
        user.is_admin = True
        user.is_superuser = True
        user.save(using=self._db)
        return user
