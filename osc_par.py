"""Compare imports: python par.py VARIANT MESSAGES  (one process per run, so the peak memory is its own)"""
import json, multiprocessing as mp, queue, sys, tempfile, threading, time, unicodedata
from datetime import timezone
from itertools import islice
from pathlib import Path

ROOT = Path(sys.argv[3] if len(sys.argv) > 3 else ".").resolve()
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "bench"), str(ROOT / "src")]
import trunkgen
from bench import peak_mb
from tintrunk import pipeline as p, store, substring
from tintrunk.export import Export
from tintrunk.folding import fold
from tintrunk.importers import IMPORTERS

SQL = ("INSERT OR IGNORE INTO messages (import_id, chat_id, alias_id, sent_at, body,"
       " search_key, source_id, reply_to, attachment, fingerprint) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)")
LIMIT = 4
T = {"read+fold": 0.0, "insert": 0.0, "index": 0.0, "wait": 0.0}


def parsed(export, importer):
    seen = {}
    messages = p._guard(importer.read(export), export)
    while True:
        s = time.perf_counter()
        batch = []
        for m in islice(messages, p.BATCH):
            body = unicodedata.normalize("NFC", m.body)
            batch.append((m.chat, m.sender, int(m.sent_at.timestamp() * 1000), body, fold(body),
                          m.source_id, m.reply_to, m.attachment, p._fingerprint(importer.name, m, seen)))
        T["read+fold"] += time.perf_counter() - s
        if not batch:
            return
        yield batch


def by_thread(export, importer):
    q = queue.Queue(LIMIT)
    def work():
        for b in parsed(export, importer):
            q.put(b)
        q.put(None)
    threading.Thread(target=work, daemon=True).start()
    while True:
        s = time.perf_counter(); b = q.get(); T["wait"] += time.perf_counter() - s
        if b is None:
            return
        yield b


def child(path, q):
    with Export(path) as export:
        importer = next(i for i in IMPORTERS if i.detect(export))
        for b in parsed(export, importer):
            q.put(b)
        q.put(None)


def by_process(export, importer):
    ctx = mp.get_context("spawn")
    q = ctx.Queue(LIMIT)
    w = ctx.Process(target=child, args=(export.path, q), daemon=True)
    w.start()
    while True:
        s = time.perf_counter(); b = q.get(); T["wait"] += time.perf_counter() - s
        if b is None:
            break
        yield b
    w.join()


def add(con, path, source):
    with Export(path) as export:
        importer = next(i for i in IMPORTERS if i.detect(export))
        con.execute("BEGIN IMMEDIATE")
        iid = con.execute("INSERT INTO imports (file, sha256, app, imported_at) VALUES (?, ?, ?, ?)",
                          (export.name, p._sha256(export.path), importer.name, 0)).lastrowid
        last = con.execute("SELECT coalesce(max(id), 0) FROM messages").fetchone()[0]
        chats, aliases = {}, {}
        for batch in source(export, importer):
            s = time.perf_counter()
            rows = []
            for chat, sender, *rest in batch:
                if chat not in chats:
                    chats[chat] = p._chat(con, importer.name, chat)
                if sender not in aliases:
                    aliases[sender] = p._alias(con, importer.name, sender)
                rows.append((iid, chats[chat], aliases[sender], *rest))
            con.executemany(SQL, rows)
            T["insert"] += time.perf_counter() - s
        s = time.perf_counter()
        for table, column in substring.indexes(con):
            con.execute(f"INSERT INTO {table} (rowid, {column}) SELECT id, {column} FROM messages WHERE id > ?", (last,))
        con.execute("COMMIT")
        T["index"] += time.perf_counter() - s
        return con.execute("SELECT count(*) FROM messages WHERE id > ?", (last,)).fetchone()[0]


def main():
    variant, count = sys.argv[1], int(sys.argv[2])
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder, "WhatsApp Chat with Bench.txt")
        with path.open("w", encoding="utf-8", newline="\n") as f:
            f.writelines(map(trunkgen.whatsapp_line, trunkgen.many(count)))
        con = store.connect(Path(folder, "home"))
        out = {"variant": variant, "python": sys.version.split()[0]}
        for name, expect in (("first", count), ("second", 0)):
            for k in T: T[k] = 0.0
            s = time.perf_counter()
            if variant == "main":
                n = p.add(con, path).added
            else:
                n = add(con, path, {"one": parsed, "thread": by_thread, "process": by_process}[variant])
            out[name] = round(time.perf_counter() - s, 2)
            assert n == expect, (n, expect)
            if variant != "main":
                out[name + "_parts"] = {k: round(v, 2) for k, v in T.items()}
        out["peak_mb"] = round(peak_mb())
        con.close()
    print(json.dumps(out), flush=True)


if __name__ == "__main__":
    main()
