from threading import get_ident

from django.db import transaction
from django.dispatch import Signal
from django.test import SimpleTestCase, TransactionTestCase

from .models import SignalAudit, SignalRecord
from .rectangle import Rectangle


class SignalDispatchTests(SimpleTestCase):
    def test_send_waits_for_receiver_to_finish(self):
        signal = Signal()
        events = []

        def receiver(sender, **kwargs):
            events.append("receiver started")
            events.append("receiver finished")
            return "receiver result"

        signal.connect(receiver)
        events.append("caller before send")
        responses = signal.send(sender=self.__class__)
        events.append("caller after send")

        self.assertEqual(
            events,
            [
                "caller before send",
                "receiver started",
                "receiver finished",
                "caller after send",
            ],
        )
        self.assertEqual(responses, [(receiver, "receiver result")])

    def test_send_runs_sync_receiver_on_callers_thread(self):
        signal = Signal()

        def receiver(sender, **kwargs):
            return get_ident()

        signal.connect(receiver)
        caller_thread_id = get_ident()
        [(called_receiver, receiver_thread_id)] = signal.send(sender=self.__class__)

        self.assertIs(called_receiver, receiver)
        self.assertEqual(receiver_thread_id, caller_thread_id)


class IntentionalRollback(Exception):
    pass


class SignalTransactionTests(TransactionTestCase):
    def test_caller_and_receiver_writes_roll_back_together(self):
        self.assertTrue(transaction.get_autocommit())
        self.assertFalse(SignalRecord.objects.exists())
        self.assertFalse(SignalAudit.objects.exists())

        with self.assertRaises(IntentionalRollback):
            with transaction.atomic():
                record = SignalRecord.objects.create(label="rollback")
                self.assertTrue(SignalRecord.objects.filter(pk=record.pk).exists())
                self.assertTrue(SignalAudit.objects.filter(record=record).exists())
                raise IntentionalRollback

        self.assertFalse(SignalRecord.objects.exists())
        self.assertFalse(SignalAudit.objects.exists())

    def test_caller_and_receiver_writes_commit_together(self):
        with transaction.atomic():
            record = SignalRecord.objects.create(label="commit")

        self.assertTrue(SignalRecord.objects.filter(pk=record.pk).exists())
        self.assertTrue(SignalAudit.objects.filter(record=record).exists())


class RectangleTests(SimpleTestCase):
    def test_yields_length_then_width(self):
        items = iter(Rectangle(8, 3))

        self.assertEqual(next(items), {"length": 8})
        self.assertEqual(next(items), {"width": 3})
        with self.assertRaises(StopIteration):
            next(items)

    def test_each_iteration_starts_at_length(self):
        rectangle = Rectangle(8, 3)
        expected = [{"length": 8}, {"width": 3}]

        self.assertEqual(list(rectangle), expected)
        self.assertEqual(list(rectangle), expected)

    def test_dimensions_must_be_integers(self):
        for length, width in [(8.5, 3), (8, "3"), (True, 3)]:
            with self.subTest(length=length, width=width):
                with self.assertRaises(TypeError):
                    Rectangle(length, width)
