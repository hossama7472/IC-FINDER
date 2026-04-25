from app.core.security import get_password_hash
from app.db.session import SessionLocal
from app.models.models import RoleEnum, User


def main():
    db = SessionLocal()
    phone = "+10000000000"
    existing = db.query(User).filter(User.phone_number == phone).first()
    if existing:
        print("Admin already exists")
        return
    admin = User(
        phone_number=phone,
        password_hash=get_password_hash("Admin@12345"),
        role=RoleEnum.ADMIN,
        is_active=True,
        otp_verified=True,
    )
    db.add(admin)
    db.commit()
    print("Admin created: +10000000000 / Admin@12345")


if __name__ == "__main__":
    main()
