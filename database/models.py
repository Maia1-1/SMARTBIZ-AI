
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import (
    String,
    Integer,
    Boolean,
    DateTime,
    Date,
    Numeric,
    Text,
    ForeignKey,
    Index,
    JSON
)

from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship
)


# ==========================================
# 1. CLASE BASE
# ==========================================

class Base(DeclarativeBase):
    pass


# ==========================================
# 2. NEGOCIOS
# ==========================================

class Business(Base):

    __tablename__ = "businesses"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    business_name: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    sector: Mapped[str] = mapped_column(
        String(100), default="General"
    )

    phone: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True
    )

    email: Mapped[Optional[str]] = mapped_column(
        String(150), nullable=True
    )

    address: Mapped[Optional[str]] = mapped_column(
        String(250), nullable=True
    )

    currency: Mapped[str] = mapped_column(
        String(3), default="COP"
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    users: Mapped[list["User"]] = relationship(
        back_populates="business",
        cascade="all, delete-orphan"
    )

    customers: Mapped[list["Customer"]] = relationship(
        back_populates="business",
        cascade="all, delete-orphan"
    )

    employees: Mapped[list["Employee"]] = relationship(
        back_populates="business",
        cascade="all, delete-orphan"
    )

    services: Mapped[list["Service"]] = relationship(
        back_populates="business",
        cascade="all, delete-orphan"
    )

    appointments: Mapped[list["Appointment"]] = relationship(
        back_populates="business",
        cascade="all, delete-orphan"
    )

    incomes: Mapped[list["Income"]] = relationship(
        back_populates="business",
        cascade="all, delete-orphan"
    )

    expenses: Mapped[list["Expense"]] = relationship(
        back_populates="business",
        cascade="all, delete-orphan"
    )

    alerts: Mapped[list["FinancialAlert"]] = relationship(
        back_populates="business",
        cascade="all, delete-orphan"
    )


# ==========================================
# 3. USUARIOS
# ==========================================

class User(Base):

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    business_id: Mapped[int] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    full_name: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(150), unique=True, nullable=False
    )

    password_hash: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    role: Mapped[str] = mapped_column(
        String(30), default="admin"
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    business: Mapped["Business"] = relationship(
        back_populates="users"
    )

    employee: Mapped[Optional["Employee"]] = relationship(
        back_populates="user",
        uselist=False
    )


# ==========================================
# 4. CLIENTES
# ==========================================

class Customer(Base):

    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    business_id: Mapped[int] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    full_name: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    phone: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    email: Mapped[Optional[str]] = mapped_column(
        String(150), nullable=True
    )

    notes: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    business: Mapped["Business"] = relationship(
        back_populates="customers"
    )

    appointments: Mapped[list["Appointment"]] = relationship(
        back_populates="customer"
    )


# ==========================================
# 5. EMPLEADOS
# ==========================================

class Employee(Base):

    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    business_id: Mapped[int] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    user_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        unique=True,
        nullable=True
    )

    full_name: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    phone: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True
    )

    position: Mapped[Optional[str]] = mapped_column(
        String(100), nullable=True
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True
    )

    business: Mapped["Business"] = relationship(
        back_populates="employees"
    )

    user: Mapped[Optional["User"]] = relationship(
        back_populates="employee"
    )

    appointments: Mapped[list["Appointment"]] = relationship(
        back_populates="employee"
    )


# ==========================================
# 6. SERVICIOS
# ==========================================

class Service(Base):

    __tablename__ = "services"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    business_id: Mapped[int] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    service_name: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    category: Mapped[Optional[str]] = mapped_column(
        String(100), nullable=True
    )

    description: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True
    )

    price: Mapped[float] = mapped_column(
        Numeric(12, 2), nullable=False
    )

    duration_minutes: Mapped[int] = mapped_column(
        Integer, default=60
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True
    )

    business: Mapped["Business"] = relationship(
        back_populates="services"
    )

    appointments: Mapped[list["Appointment"]] = relationship(
        back_populates="service"
    )


# ==========================================
# 7. CITAS
# ==========================================

class Appointment(Base):

    __tablename__ = "appointments"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    business_id: Mapped[int] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id"),
        nullable=False,
        index=True
    )

    service_id: Mapped[int] = mapped_column(
        ForeignKey("services.id"),
        nullable=False,
        index=True
    )

    employee_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("employees.id"),
        nullable=True,
        index=True
    )

    scheduled_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True
    )

    status: Mapped[str] = mapped_column(
        String(30), default="pending"
    )

    total_price: Mapped[float] = mapped_column(
        Numeric(12, 2), nullable=False
    )

    notes: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    business: Mapped["Business"] = relationship(
        back_populates="appointments"
    )

    customer: Mapped["Customer"] = relationship(
        back_populates="appointments"
    )

    service: Mapped["Service"] = relationship(
        back_populates="appointments"
    )

    employee: Mapped[Optional["Employee"]] = relationship(
        back_populates="appointments"
    )


# ==========================================
# 8. INGRESOS
# ==========================================

class Income(Base):

    __tablename__ = "incomes"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    business_id: Mapped[int] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    appointment_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("appointments.id"),
        nullable=True
    )

    description: Mapped[str] = mapped_column(
        String(200), nullable=False
    )

    category: Mapped[str] = mapped_column(
        String(100), default="Servicios"
    )

    amount: Mapped[float] = mapped_column(
        Numeric(12, 2), nullable=False
    )

    payment_method: Mapped[str] = mapped_column(
        String(50), default="Efectivo"
    )

    income_date: Mapped[Date] = mapped_column(
        Date, nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    business: Mapped["Business"] = relationship(
        back_populates="incomes"
    )


# ==========================================
# 9. EGRESOS
# ==========================================

class Expense(Base):

    __tablename__ = "expenses"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    business_id: Mapped[int] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    appointment_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("appointments.id"),
        nullable=True
    )

    description: Mapped[str] = mapped_column(
        String(200), nullable=False
    )

    category: Mapped[str] = mapped_column(
        String(100), default="Operativo"
    )

    amount: Mapped[float] = mapped_column(
        Numeric(12, 2), nullable=False
    )

    payment_method: Mapped[str] = mapped_column(
        String(50), default="Efectivo"
    )

    expense_date: Mapped[Date] = mapped_column(
        Date, nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    business: Mapped["Business"] = relationship(
        back_populates="expenses"
    )


# ==========================================
# 10. ALERTAS DE SEGURIDAD FINANCIERA
# ==========================================

class FinancialAlert(Base):

    __tablename__ = "financial_alerts"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    business_id: Mapped[int] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    alert_type: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    severity: Mapped[str] = mapped_column(
        String(30), default="medium"
    )

    title: Mapped[str] = mapped_column(
        String(200), nullable=False
    )

    description: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30), default="pending"
    )

    extra_data: Mapped[Optional[dict]] = mapped_column(
        JSON, nullable=True
    )

    detected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    resolved_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    business: Mapped["Business"] = relationship(
        back_populates="alerts"
    )


# ==========================================
# 11. INDICES DE CONSULTA
# ==========================================

Index(
    "ix_appointments_business_schedule",
    Appointment.business_id,
    Appointment.scheduled_at
)

Index(
    "ix_incomes_business_date",
    Income.business_id,
    Income.income_date
)

Index(
    "ix_expenses_business_date",
    Expense.business_id,
    Expense.expense_date
)
