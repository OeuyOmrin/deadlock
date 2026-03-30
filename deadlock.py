"""
Banking Deadlock Simulation
============================
PART 1 — DeadlockTransfer  : threads lock accounts in opposite order → circular wait → DEADLOCK
PART 2 — SafeTransfer       : threads always lock accounts in global (alphabetical) order → NO deadlock
"""

import threading
import time

# ──────────────────────────────────────────────
#  Account
# ──────────────────────────────────────────────
class Account:
    def __init__(self, name: str, balance: int):
        self.name    = name
        self.balance = balance
        self.lock    = threading.Lock()

    def __repr__(self):
        return f"{self.name}(${self.balance})"


# ──────────────────────────────────────────────
#  VERSION 1 — DEADLOCK
#  Each thread locks its own "from" first, then
#  waits for "to" (already held by the other).
# ──────────────────────────────────────────────
class DeadlockTransfer:
    @staticmethod
    def transfer(from_acc: Account, to_acc: Account, amount: int):
        tname = threading.current_thread().name

        print(f"[DEADLOCK]  {tname}  trying  to lock  FROM  {from_acc.name}")
        from_acc.lock.acquire()
        print(f"[DEADLOCK]  {tname}  LOCKED           FROM  {from_acc.name}")

        time.sleep(0.3)          # widen race window so deadlock is reliable

        print(f"[DEADLOCK]  {tname}  trying  to lock  TO    {to_acc.name}   <-- will block forever")
        to_acc.lock.acquire()    # ← DEADLOCK POINT
        print(f"[DEADLOCK]  {tname}  LOCKED           TO    {to_acc.name}")

        from_acc.balance -= amount
        to_acc.balance   += amount
        print(f"[DEADLOCK]  {tname}  transfer ${amount} done  "
              f"({from_acc.name}=${from_acc.balance}  {to_acc.name}=${to_acc.balance})")

        to_acc.lock.release()
        from_acc.lock.release()


# ──────────────────────────────────────────────
#  VERSION 2 — GLOBAL ORDERING  (no deadlock)
#  Always acquire locks in alphabetical order.
#  Both threads agree on the same order, so no
#  circular wait can form.
# ──────────────────────────────────────────────
class SafeTransfer:
    @staticmethod
    def transfer(acc_a: Account, acc_b: Account, amount: int):
        tname = threading.current_thread().name

        # canonical lock order
        first, second = (acc_a, acc_b) if acc_a.name < acc_b.name else (acc_b, acc_a)

        print(f"[SAFE]  {tname}  trying  to lock  FIRST   {first.name}")
        first.lock.acquire()
        print(f"[SAFE]  {tname}  LOCKED           FIRST   {first.name}")

        time.sleep(0.3)          # same delay — ordering prevents deadlock

        print(f"[SAFE]  {tname}  trying  to lock  SECOND  {second.name}")
        second.lock.acquire()
        print(f"[SAFE]  {tname}  LOCKED           SECOND  {second.name}")

        acc_a.balance -= amount
        acc_b.balance += amount
        print(f"[SAFE]  {tname}  transfer ${amount} done  "
              f"({acc_a.name}=${acc_a.balance}  {acc_b.name}=${acc_b.balance})")

        second.lock.release()
        first.lock.release()


# ──────────────────────────────────────────────
#  Main
# ──────────────────────────────────────────────
def main():

    # ── PART 1 : DEADLOCK ──────────────────────────────────────
    print("=" * 62)
    print("  PART 1 — DEADLOCK SIMULATION")
    print("  Thread-1: Account-1 → Account-2  ($100)")
    print("  Thread-2: Account-2 → Account-1  ($200)")
    print("  Expected: program hangs (deadlock detected after 3 s)")
    print("=" * 62)

    acc1 = Account("Account-1", 1000)
    acc2 = Account("Account-2", 1000)

    t1 = threading.Thread(
        target=DeadlockTransfer.transfer, args=(acc1, acc2, 100),
        name="Thread-1", daemon=True)
    t2 = threading.Thread(
        target=DeadlockTransfer.transfer, args=(acc2, acc1, 200),
        name="Thread-2", daemon=True)

    t1.start()
    t2.start()

    t1.join(timeout=3.0)
    t2.join(timeout=3.0)

    if t1.is_alive() or t2.is_alive():
        print()
        print("*** DEADLOCK DETECTED — threads still blocked after 3 s ***")
        print("    (daemon threads will be abandoned; continuing to Part 2)")
    else:
        print("    [no deadlock occurred this run — try again]")

    print()
    time.sleep(0.2)

    # ── PART 2 : GLOBAL ORDERING ───────────────────────────────
    print("=" * 62)
    print("  PART 2 — GLOBAL ORDERING SOLUTION  (no deadlock)")
    print("  Thread-3: Account-1 → Account-2  ($100)")
    print("  Thread-4: Account-2 → Account-1  ($200)")
    print("  Both threads lock in alphabetical order (Account-1 first)")
    print("=" * 62)

    acc3 = Account("Account-1", 1000)
    acc4 = Account("Account-2", 1000)

    t3 = threading.Thread(
        target=SafeTransfer.transfer, args=(acc3, acc4, 100),
        name="Thread-3")
    t4 = threading.Thread(
        target=SafeTransfer.transfer, args=(acc4, acc3, 200),
        name="Thread-4")

    t3.start()
    t4.start()
    t3.join()
    t4.join()

    print()
    print("*** PART 2 FINISHED — No deadlock, both transfers completed ***")
    print(f"    Final balances:  {acc3.name} = ${acc3.balance}   "
          f"{acc4.name} = ${acc4.balance}")


if __name__ == "__main__":
    main()