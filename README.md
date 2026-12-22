# AccuKnox Django Trainee Assignment

This Django project contains three executable signal demonstrations and an iterable Python `Rectangle`. The demonstrations run through Django's test runner, which isolates the database tests in a temporary SQLite database.

## Run locally

Use Python 3.12 or newer. This project was verified with Python 3.15.2 and Django 6.1.1.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py check
python manage.py test --verbosity 2
```

On Windows PowerShell, use `py -3 -m venv .venv` and `.\.venv\Scripts\Activate.ps1`. The test runner applies the migrations itself. To create a local SQLite database for interactive use, run `python manage.py migrate`.

## Topic 1 · Django signals

### 1. Are signals synchronous by default?

With the standard synchronous dispatch method, `Signal.send()`, the caller waits for its receivers to finish. The test records the caller before sending, the receiver starting and finishing, and the caller after sending. It checks that exact order and verifies that the receiver's result is already available when `send()` returns. This proof uses no sleeps or timing thresholds. Django also offers `await signal.asend(...)` for asynchronous dispatch.

```sh
python manage.py test demonstrations.tests.SignalDispatchTests.test_send_waits_for_receiver_to_finish -v 2
```

### 2. Does the receiver run in the same thread?

A regular `def` receiver called through `Signal.send()` runs on the caller's thread. The caller records `threading.get_ident()` immediately before sending, and the receiver returns its own thread ID. The test checks that they match. This guarantee applies to the synchronous path demonstrated here. Django adapts receivers across calling styles when necessary, so the same-thread answer should be scoped to `send()` and a synchronous receiver.

```sh
python manage.py test demonstrations.tests.SignalDispatchTests.test_send_runs_sync_receiver_on_callers_thread -v 2
```

### 3. Does the receiver share the caller's transaction?

When the caller has an active transaction, a synchronous receiver's database work joins that transaction if it uses the same database connection. The caller creates a `SignalRecord` inside `transaction.atomic()`. Django dispatches `post_save`, and the receiver creates a `SignalAudit` using the database alias supplied by the signal. The test confirms that both rows exist inside the block, then raises an exception. After the exception exits the block, both rows are gone. A companion test checks that both rows persist when the block exits successfully.

`TransactionTestCase` lets the test start in autocommit and exercise real transaction boundaries. Django's usual `TestCase` adds its own transaction wrapping. Under default autocommit, code outside an active transaction has no caller transaction for the receiver to join. For work that should run only after a successful commit, Django provides `transaction.on_commit(callback, using=using)`.

```sh
python manage.py test demonstrations.tests.SignalTransactionTests -v 2
```

References: [Django signals](https://docs.djangoproject.com/en/6.1/topics/signals/) and [database transactions](https://docs.djangoproject.com/en/6.1/topics/db/transactions/).

## Topic 2 · Iterable Rectangle

```python
from demonstrations.rectangle import Rectangle

for dimension in Rectangle(length=8, width=3):
    print(dimension)

# {'length': 8}
# {'width': 3}
```

`__iter__()` is a generator method. The first `next()` reaches the first `yield`, and the second resumes at the second `yield`. The next call raises `StopIteration`, which ends a `for` loop. Every call to `iter(rectangle)` starts a fresh generator, so the same rectangle can be iterated over again.

```sh
python manage.py test demonstrations.tests.RectangleTests -v 2
```

## Code map

| File | Purpose |
| --- | --- |
| `demonstrations/tests.py` | Executable demonstrations and assertions for all four questions |
| `demonstrations/models.py` | Caller record and receiver audit models |
| `demonstrations/signals.py` | Synchronous `post_save` receiver |
| `demonstrations/apps.py` | Registers the receiver during Django startup |
| `demonstrations/rectangle.py` | Iterable Rectangle implementation |
