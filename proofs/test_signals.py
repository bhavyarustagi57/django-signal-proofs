import threading

from django.db import IntegrityError, transaction
from django.dispatch import Signal, receiver
from django.test import SimpleTestCase, TransactionTestCase

from .models import Order, Receipt


class DispatchTests(SimpleTestCase):
    def test_q1_send_waits_for_receiver(self):
        signal = Signal()
        events = []

        @receiver(signal)
        def observe(sender, **kwargs):
            events.append("receiver")
            return "finished"

        events.append("before")
        responses = signal.send(sender=self)
        events.append("after")

        self.assertEqual(events, ["before", "receiver", "after"])
        self.assertEqual(responses, [(observe, "finished")])

    def test_q2_receiver_runs_on_calling_thread(self):
        signal = Signal()

        @receiver(signal)
        def identify(sender, **kwargs):
            return threading.current_thread()

        caller = threading.current_thread()
        [(handler, observed)] = signal.send(sender=self)
        self.assertIs(handler, identify)
        self.assertIs(observed, caller)


class TransactionTests(TransactionTestCase):
    def test_q3_caller_rollback_undoes_both_inserts(self):
        class CancelOrder(Exception):
            pass

        with self.assertRaises(CancelOrder):
            with transaction.atomic():
                Order.objects.create(reference="A")
                self.assertTrue(Order.objects.filter(reference="A").exists())
                self.assertTrue(Receipt.objects.filter(order_reference="A").exists())
                raise CancelOrder

        self.assertFalse(Order.objects.exists())
        self.assertFalse(Receipt.objects.exists())

    def test_autocommit_keeps_order_when_receipt_fails(self):
        self.assertTrue(transaction.get_autocommit())
        # Force a unique constraint violation in the post_save receiver.
        Receipt.objects.create(order_reference="B")
        with self.assertRaises(IntegrityError):
            Order.objects.create(reference="B")

        self.assertTrue(Order.objects.filter(reference="B").exists())
        self.assertEqual(Receipt.objects.count(), 1)
