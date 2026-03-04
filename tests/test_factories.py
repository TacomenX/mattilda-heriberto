from decimal import Decimal

from app.models.mixins import EventStatus
from app.modules.invoices.models import Invoice
from app.modules.schools.models import School
from app.modules.students.models import Student
from tests.factories import (
    InvoiceFactory,
    PaymentFactory,
    SchoolFactory,
    StudentFactory,
)


def test_school_factory():
    school = SchoolFactory.build()
    assert isinstance(school, School)
    assert school.name is not None
    assert school.email is not None


def test_student_factory():
    student = StudentFactory.build()
    assert isinstance(student, Student)
    assert student.first_name is not None
    assert student.school is not None
    assert isinstance(student.school, School)


def test_invoice_factory():
    invoice = InvoiceFactory.build()
    assert isinstance(invoice, Invoice)
    assert invoice.school is not None
    assert invoice.student is not None
    assert invoice.student.school == invoice.school


def test_invoice_financial_event_mixin():
    invoice = InvoiceFactory.build(total=Decimal("150.00"), status=EventStatus.ACTIVE)
    assert invoice.event_date == invoice.issue_date
    assert invoice.amount == Decimal("150.00")

    invoice.status = EventStatus.CANCELLED


def test_payment_financial_event_mixin():
    payment = PaymentFactory.build(amount=Decimal("150.00"), status=EventStatus.ACTIVE)
    assert payment.event_date == payment.payment_date
    assert payment.amount == Decimal("150.00")

    payment.status = EventStatus.CANCELLED
