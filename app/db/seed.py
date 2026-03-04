import asyncio
import random
import sys
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.models.mixins import EventStatus
from app.modules.invoices.models import Invoice
from app.modules.payments.models import Payment
from app.modules.schools.models import School
from app.modules.students.models import Student
from tests.factories import (
    InvoiceFactory,
    PaymentFactory,
    SchoolFactory,
    StudentFactory,
)


async def clear_database(session: AsyncSession):
    """
    Clears all existing data from the database.
    The order of deletion is important to avoid foreign key constraint violations.
    """

    print("Clearing existing data...")
    await session.execute(delete(Payment))
    await session.execute(delete(Invoice))
    await session.execute(delete(Student))
    await session.execute(delete(School))
    await session.commit()
    print("Database cleared.")


async def seed_data():
    """
    Generates and inserts seed data into the database.
    """
    print("Starting database seeding...")
    async with AsyncSessionLocal() as session:
        try:
            await clear_database(session)

            # 1. Create 3 schools
            print("Creating schools...")
            schools = [SchoolFactory() for _ in range(3)]
            session.add_all(schools)
            await session.commit()
            for s in schools:
                await session.refresh(s)

            # 2. Create 5 students across those schools
            print("Creating students...")
            students = []
            for i in range(5):
                school = random.choice(schools)
                student = StudentFactory(school=school)
                students.append(student)

            session.add_all(students)
            await session.commit()
            for s in students:
                await session.refresh(s)

            # 3. Create 8 invoices (some active, some cancelled)
            print("Creating invoices...")
            invoices = []
            today = date.today()
            for i in range(8):
                student = random.choice(students)
                # Ensure relationship is consistent
                school = student.school

                status = EventStatus.ACTIVE if i < 6 else EventStatus.CANCELLED
                amount = Decimal(random.choice(["50.00", "100.00", "150.00", "200.00"]))

                invoice = InvoiceFactory(
                    student=student,
                    school=school,
                    total=amount,
                    status=status,
                    issue_date=today - timedelta(days=random.randint(1, 30)),
                )
                invoices.append(invoice)

            session.add_all(invoices)

            # 4. Create 6 payments (some active, some cancelled)
            print("Creating payments...")
            payments = []
            for i in range(6):
                student = random.choice(students)
                school = student.school

                status = EventStatus.ACTIVE if i < 4 else EventStatus.CANCELLED
                amount = Decimal(
                    random.choice(["30.00", "40.00", "50.00", "100.00", "150.00"])
                )

                payment = PaymentFactory(
                    student=student,
                    school=school,
                    amount=amount,
                    status=status,
                    payment_date=today - timedelta(days=random.randint(0, 15)),
                )
                payments.append(payment)

            session.add_all(payments)

            await session.commit()
            print("Seeding completed successfully!")

            # Print summary
            print(f"Created {len(schools)} schools")
            print(f"Created {len(students)} students")
            print(f"Created {len(invoices)} invoices")
            print(f"Created {len(payments)} payments")

        except Exception as e:
            print(f"Error during seeding: {e}")
            await session.rollback()
            sys.exit(1)
        finally:
            await session.close()


if __name__ == "__main__":
    asyncio.run(seed_data())
