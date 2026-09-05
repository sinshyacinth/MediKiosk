from datetime import date
from pydantic import BaseModel, EmailStr, Field, ConfigDict, model_validator

class RegisterRequest(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    date_of_birth: date
    gender: str = Field(min_length=1, max_length=30)
    phone: str | None = Field(default=None, min_length=1, max_length=20)
    email: EmailStr | None = None
    address: str | None = Field(default=None, max_length=1000)
    blood_group: str | None = Field(default=None, max_length=5)
    height_cm: float | None = Field(default=None, gt=0)
    weight_kg: float | None = Field(default=None, gt=0)
    abha_id: str | None = Field(default=None, max_length=14)
    password: str = Field(min_length=8)
    username: str | None = Field(default=None, max_length=100)

    @model_validator(mode="after")
    def require_login_identifier(self):
        if not any((self.phone, self.email, self.username, self.abha_id)):
            raise ValueError("At least one login identifier is required: phone, email, username, or ABHA ID")
        return self


class LoginRequest(BaseModel):
    login_method: str = Field(default='phone')
    identifier: str = Field(min_length=1)
    password: str = Field(min_length=1)

class UserResponse(BaseModel):
    id: str; role: str; name: str; abha_id: str | None = None
class RegisterResponse(BaseModel): success: bool; user: UserResponse
class LoginResponse(BaseModel): success: bool; access_token: str; token_type: str='bearer'; expires_in: int; user: UserResponse
class ForgotPasswordRequest(BaseModel): identifier: str = Field(min_length=1)
class ForgotPasswordResponse(BaseModel): success: bool; message: str
class LogoutResponse(BaseModel): success: bool; message: str
