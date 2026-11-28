
import itertools
import random
import threading
import time

# ----------------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------------
POOL_CAPACITY = 16        # total memory blocks in the pool
NUM_WORKERS = 3           # number of mutator threads
OPS_PER_WORKER = 6        # actions each worker performs
GC_INTERVAL = 0.15        # seconds between periodic collections
GC_WORK_TIME = 0.02       # simulated time spent tracing the heap
SEED = 8                 # makes each worker's choices repeatable

SHARED_ROOT = "globals"   # name of the root set shared by all threads

# ----------------------------------------------------------------------------
# Logging (its own lock so lines from different threads never interleave)
# ----------------------------------------------------------------------------
_print_lock = threading.Lock()
_start_time = time.perf_counter()


def log(tag, message):
    elapsed = time.perf_counter() - _start_time
    name = threading.current_thread().name
    with _print_lock:
        print(f"[{elapsed:6.3f}s] {name:<10} {tag:<8} {message}")


class OutOfMemory(Exception):
    """Raised when no free run of blocks exists, even after a collection."""


# ----------------------------------------------------------------------------
# Simulated heap object
# ----------------------------------------------------------------------------
class SimObject:
    def __init__(self, oid, owner, size, start_block):
        self.oid = oid
        self.owner = owner            # thread that created the object
        self.size = size              # number of blocks it occupies
        self.start = start_block      # first block in the pool
        self.refs = set()             # ids of objects this object points to
        self.marked = False           # mark bit used by the collector

    def blocks(self):
        return range(self.start, self.start + self.size)


# ----------------------------------------------------------------------------
# Shared memory pool and mark-and-sweep collector
# ----------------------------------------------------------------------------
class MemoryPool:
    def __init__(self, capacity):
        self.capacity = capacity
        self.blocks = [None] * capacity   # block index -> object id or None
        self.heap = {}                    # object id -> SimObject
        self.roots = {SHARED_ROOT: set()} # root-set name -> set of object ids
        self.lock = threading.Lock()      # guards ALL state above
        self.gc_running = False
        self._ids = itertools.count(1)
        self.stats = {"allocated": 0, "reclaimed": 0, "blocks_reclaimed": 0,
                      "gc_cycles": 0, "oom_events": 0, "lock_waits": 0}

    # --- lock helper that reports when a thread is blocked by the collector --
    def _acquire(self):
        if not self.lock.acquire(blocking=False):
            if self.gc_running:
                self.stats["lock_waits"] += 1
                log("BLOCKED", "waiting for pool lock (GC is stopping the world)")
            self.lock.acquire()

    # --- helpers (caller must hold the lock) ----------------------------------
    def _memory_map(self):
        """One character per block: owner thread number, or '.' if free."""
        out = []
        for oid in self.blocks:
            out.append("." if oid is None else self.heap[oid].owner[-1])
        return "[" + "".join(out) + "]"

    def _find_free_run(self, size):
        """First-fit search for `size` contiguous free blocks."""
        run = 0
        for i, oid in enumerate(self.blocks):
            run = run + 1 if oid is None else 0
            if run == size:
                return i - size + 1
        return None

    # --- allocation -----------------------------------------------------------
    def allocate(self, size, parent=None, rooted=True):
        """Allocate an object. If `parent` is given, the parent points to it."""
        me = threading.current_thread().name
        self._acquire()
        try:
            start = self._find_free_run(size)
            if start is None:
                # Allocation failure triggers an immediate collection.
                log("OOM", f"no {size} free block(s); triggering GC  {self._memory_map()}")
                self._collect_locked(reason=f"allocation failure in {me}")
                start = self._find_free_run(size)
                if start is None:
                    self.stats["oom_events"] += 1
                    raise OutOfMemory(size)

            oid = next(self._ids)
            obj = SimObject(oid, me, size, start)
            for b in obj.blocks():
                self.blocks[b] = oid
            self.heap[oid] = obj
            if parent is not None and parent in self.heap:
                self.heap[parent].refs.add(oid)
            if rooted:
                self.roots.setdefault(me, set()).add(oid)
            self.stats["allocated"] += 1

            link = f", referenced by obj#{parent}" if parent else ""
            log("ALLOC", f"obj#{oid} -> blocks {start}-{start + size - 1}"
                         f"{link}  {self._memory_map()}")
            return oid
        finally:
            self.lock.release()

    # --- mutator operations on references -------------------------------------
    def add_reference(self, src, dst):
        self._acquire()
        try:
            if src in self.heap and dst in self.heap:
                self.heap[src].refs.add(dst)
                log("LINK", f"obj#{src} -> obj#{dst}")
        finally:
            self.lock.release()

    def release_root(self, oid):
        """Drop a root reference. The object is NOT freed here; it only becomes
        garbage if nothing else can reach it."""
        me = threading.current_thread().name
        self._acquire()
        try:
            self.roots.get(me, set()).discard(oid)
            log("RELEASE", f"dropped root to obj#{oid} (eligible for GC if unreachable)")
        finally:
            self.lock.release()

    def publish(self, oid):
        """Thread interaction: move an object into the shared root set so other
        threads (and the collector) see it as live."""
        self._acquire()
        try:
            self.roots[SHARED_ROOT].add(oid)
            log("SHARE", f"obj#{oid} published to shared '{SHARED_ROOT}' roots")
        finally:
            self.lock.release()

    def take_shared(self):
        """Thread interaction: adopt an object another thread published."""
        me = threading.current_thread().name
        self._acquire()
        try:
            for oid in sorted(self.roots[SHARED_ROOT]):
                if self.heap[oid].owner != me:
                    self.roots[SHARED_ROOT].discard(oid)
                    self.roots.setdefault(me, set()).add(oid)
                    log("ADOPT", f"took obj#{oid} from {self.heap[oid].owner} via shared roots")
                    return oid
            return None
        finally:
            self.lock.release()

    def release_all(self):
        """A finished thread's stack disappears, so all its roots vanish."""
        me = threading.current_thread().name
        self._acquire()
        try:
            dropped = sorted(self.roots.pop(me, set()))
            log("EXIT", f"thread finished; roots dropped: {dropped}")
        finally:
            self.lock.release()

    # --- mark and sweep -------------------------------------------------------
    def collect(self, reason):
        self._acquire()
        try:
            self._collect_locked(reason)
        finally:
            self.lock.release()

    def _collect_locked(self, reason):
        """Stop-the-world mark-and-sweep. Caller holds the lock, so no mutator
        can change the object graph while it is being traced."""
        self.gc_running = True
        self.stats["gc_cycles"] += 1
        cycle = self.stats["gc_cycles"]

        # MARK: clear all mark bits, then trace from every root (depth-first).
        for obj in self.heap.values():
            obj.marked = False
        stack = [oid for root_set in self.roots.values() for oid in root_set]
        while stack:
            oid = stack.pop()
            obj = self.heap.get(oid)
            if obj is None or obj.marked:
                continue                      # already visited (handles cycles)
            obj.marked = True
            stack.extend(obj.refs)
        live = sorted(o.oid for o in self.heap.values() if o.marked)
        time.sleep(GC_WORK_TIME)              # tracing takes time; mutators wait

        # SWEEP: every unmarked object is unreachable -> reclaim its blocks.
        garbage = [o for o in self.heap.values() if not o.marked]
        freed = 0
        for obj in garbage:
            for b in obj.blocks():
                self.blocks[b] = None
            del self.heap[obj.oid]
            freed += obj.size
        for obj in self.heap.values():        # drop dangling edges to freed objects
            obj.refs &= self.heap.keys()

        self.stats["reclaimed"] += len(garbage)
        self.stats["blocks_reclaimed"] += freed
        if garbage:
            names = ", ".join(f"obj#{o.oid}" for o in sorted(garbage, key=lambda o: o.oid))
            log("GC", f"cycle {cycle} ({reason}): marked live {live}")
            log("SWEEP", f"cycle {cycle} reclaimed {names} ({freed} block{"s" if freed != 1 else ""})  {self._memory_map()}")
        else:
            log("GC", f"cycle {cycle} ({reason}): {len(live)} live, nothing to reclaim")
        self.gc_running = False


# ----------------------------------------------------------------------------
# Threads
# ----------------------------------------------------------------------------
def worker(pool, worker_id):
    rng = random.Random(SEED + worker_id)
    my_roots = []           # this thread's local view of its rooted objects

    def create(size, parent=None, rooted=True):
        kind = "child" if parent else "object"
        log("CREATE", f"request new {kind} of size {size}")
        try:
            oid = pool.allocate(size, parent=parent, rooted=rooted)
        except OutOfMemory:
            # Recover like a real runtime would: give up a reference and retry.
            if my_roots:
                victim = my_roots.pop(0)
                log("RECOVER", f"still out of memory; releasing obj#{victim} and retrying")
                pool.release_root(victim)
                pool.collect(reason="retry after release")
                try:
                    oid = pool.allocate(size, parent=parent, rooted=rooted)
                except OutOfMemory:
                    log("FAIL", f"allocation of size {size} failed")
                    return None
            else:
                log("FAIL", f"allocation of size {size} failed")
                return None
        if rooted:
            my_roots.append(oid)
        return oid

    for _ in range(OPS_PER_WORKER):
        action = rng.choices(["new", "child", "cycle", "release", "share", "adopt"],
                             weights=[4, 3, 1, 3, 2, 2])[0]
        if action == "new" or not my_roots:
            create(rng.randint(1, 3))
        elif action == "child":
            create(rng.randint(1, 2), parent=rng.choice(my_roots), rooted=False)
        elif action == "cycle":
            # Two objects pointing at each other, then both roots dropped:
            # unreachable garbage that reference counting could never free.
            a = create(1)
            b = create(1, parent=a, rooted=False) if a else None
            if a and b:
                pool.add_reference(b, a)
                my_roots.remove(a)
                pool.release_root(a)
        elif action == "release":
            pool.release_root(my_roots.pop(rng.randrange(len(my_roots))))
        elif action == "share":
            pool.publish(rng.choice(my_roots))
        elif action == "adopt":
            oid = pool.take_shared()
            if oid:
                my_roots.append(oid)
        time.sleep(rng.uniform(0.03, 0.09))  # let other threads run

    pool.release_all()


def collector(pool, stop_event):
    while not stop_event.wait(GC_INTERVAL):
        pool.collect(reason="periodic")


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def main():
    pool = MemoryPool(POOL_CAPACITY)
    print("=" * 96)
    print(f" Mark-and-Sweep Memory Simulation | pool = {POOL_CAPACITY} blocks | "
          f"{NUM_WORKERS} worker threads + 1 collector thread")
    print(" Memory map: one character per block, digit = owning worker, '.' = free")
    print("=" * 96)

    stop = threading.Event()
    gc_thread = threading.Thread(target=collector, args=(pool, stop), name="Collector")
    workers = [threading.Thread(target=worker, args=(pool, i), name=f"Worker-{i}")
               for i in range(1, NUM_WORKERS + 1)]

    gc_thread.start()
    for t in workers:
        t.start()
    for t in workers:
        t.join()
    stop.set()
    gc_thread.join()

    # Program shutdown: clear shared roots, then one final full collection.
    with pool.lock:
        leftover = sorted(pool.roots[SHARED_ROOT])
        pool.roots[SHARED_ROOT].clear()
    log("SHUTDOWN", f"cleared shared roots {leftover}; running final collection")
    pool.collect(reason="final")

    # Invariant checks: prove no object or block was lost or double-freed.
    with pool.lock:
        live = len(pool.heap)
        used = sum(1 for b in pool.blocks if b is not None)
        s = pool.stats
        checks = {
            "allocated - reclaimed == live objects": s["allocated"] - s["reclaimed"] == live,
            "used blocks match live object sizes": used == sum(o.size for o in pool.heap.values()),
            "pool fully reclaimed at shutdown": used == 0 and live == 0,
        }
    print("=" * 96)
    print(f" Objects allocated: {s['allocated']}   reclaimed: {s['reclaimed']}   "
          f"blocks reclaimed: {s['blocks_reclaimed']}")
    print(f" GC cycles: {s['gc_cycles']}   allocations still failing after GC: {s['oom_events']}   "
          f"threads blocked by GC: {s['lock_waits']}")
    for label, ok in checks.items():
        print(f" [{'PASS' if ok else 'FAIL'}] {label}")
    print("=" * 96)


if __name__ == "__main__":
    main()
