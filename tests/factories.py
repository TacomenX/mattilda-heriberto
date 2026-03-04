import datetime
from decimal import Decimal

import factory

from app.models.mixins import EventStatus
from app.modules.invoices.models import Invoice
from app.modules.payments.models import Payment, PaymentMethod, PaymentStatus
from app.modules.schools.models import School
from app.modules.students.models import Student, StudentStatus


class SchoolFactory(factory.Factory):
    class Meta:
        model = School

    name = factory.Faker("company")
    address = factory.Faker("address")
    email = factory.Faker("email")
    phone = factory.Faker("phone_number")


class StudentFactory(factory.Factory):
    class Meta:
        model = Student

    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    email = factory.Faker("email")
    phone = factory.Faker("phone_number")
    status = StudentStatus.ACTIVE
    school = factory.SubFactory(SchoolFactory)
    enrollment_date = factory.LazyFunction(datetime.date.today)


class InvoiceFactory(factory.Factory):
    class Meta:
        model = Invoice

    school = factory.SubFactory(SchoolFactory)
    student = factory.SubFactory(
        StudentFactory, school=factory.SelfAttribute("..school")
    )
    invoice_number = factory.Sequence(lambda n: f"INV-{n:04d}")
    issue_date = factory.LazyFunction(datetime.date.today)
    due_date = factory.LazyFunction(
        lambda: datetime.date.today() + datetime.timedelta(days=30)
    )
    subtotal = factory.LazyFunction(lambda: Decimal("100.00"))
    discount_amount = factory.LazyFunction(lambda: Decimal("0.00"))
    tax = factory.LazyFunction(lambda: Decimal("16.00"))
    total = factory.LazyFunction(lambda: Decimal("116.00"))
    status = EventStatus.ACTIVE
    description = factory.Faker("sentence")


class PaymentFactory(factory.Factory):
    class Meta:
        model = Payment

    school = factory.SubFactory(SchoolFactory)
    student = factory.SubFactory(
        StudentFactory, school=factory.SelfAttribute("..school")
    )
    amount = factory.LazyFunction(lambda: Decimal("100.00"))
    payment_date = factory.LazyFunction(datetime.date.today)
    payment_method = PaymentMethod.CASH
    payment_status = PaymentStatus.COMPLETED
    status = EventStatus.ACTIVE
    reference_number = factory.Sequence(lambda n: f"REF-{n:04d}")
