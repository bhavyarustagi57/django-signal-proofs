# Django signals and an iterable Rectangle

Run the four exercises with Django's test runner. The database tests use a
temporary SQLite database and apply the included migration automatically.

## Run locally

Tested with Python 3.12 and Django 5.2.20. From the repository root, run

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py test -v 2
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`.
Expect eight passing tests. No server or external database is required.

## Django signals

### 1. Does the caller wait?

**Yes.** With a regular `def` receiver, `Signal.send()` calls the receiver
synchronously. [The dispatch tests](proofs/test_signals.py) check both the
order of events and the receiver's actual return value.

```python
events.append("before")
responses = signal.send(sender=self)
events.append("after")
self.assertEqual(events, ["before", "receiver", "after"])
self.assertEqual(responses, [(observe, "finished")])
```

The result is available when the call returns. This avoids guessing from
elapsed time or the order of printed messages.

### 2. Which thread runs the receiver?

**The calling thread** for a synchronous receiver dispatched by `send()`.
The receiver returns its own thread object. The test compares object identity.

```python
@receiver(signal)
def identify(sender, **kwargs):
    return threading.current_thread()

caller = threading.current_thread()
[(handler, observed)] = signal.send(sender=self)
self.assertIs(observed, caller)
```

These conclusions have a scope. Django also supports coroutine receivers
and `asend()`. A sync/async adapter may cross threads. Even when adapting
an async receiver, `send()` waits for its result.

### 3. Are the caller and receiver in one transaction?

**Yes, if a transaction is active and both use the same connection.**
Sending a signal does not itself wrap both writes in a transaction.
[The post_save receiver](proofs/signals.py) writes a receipt using the
database alias supplied by the order save.

| Experiment | Observed outcome |
| --- | --- |
| Inside `atomic()`, verify both rows exist, then raise an exception | Both rows disappear after rollback |
| Under autocommit, preinsert a conflicting receipt and create an order | The receiver raises `IntegrityError`. The order survives |

[TransactionTestCase](proofs/test_signals.py) allows real commits and rollbacks.
Django's ordinary `TestCase` would wrap the test in a transaction, obscuring
the autocommit control. The two tables have no cascading relationship.
For work that must wait until a successful commit, use `transaction.on_commit()`.

## Python class

[Rectangle](proofs/rectangle.py) returns a fresh generator on each iteration.

```python
from proofs.rectangle import Rectangle

assert list(Rectangle(7, 3)) == [{"length": 7}, {"width": 3}]
```

Both dimensions are required integers. Booleans are excluded even though
Python treats them as integers. The exercise specifies no range restriction.
[Tests](proofs/test_rectangle.py) cover order, reuse, independent iterators,
exhaustion, missing arguments and invalid types.
