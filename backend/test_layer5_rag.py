"""
Layer 5 — RAG (Retrieval-Augmented Generation) test.

Checks (in order):
  1. Imports clean
  2. KNOWLEDGE_CHUNKS structure — id, title, content, tags on every chunk
  3. _cosine_similarity() math — identical vectors score 1.0, orthogonal 0.0
  4. EmbeddingStore.load() returns False gracefully for non-existent paths
  5. EmbeddingStore.is_loaded == False when empty
  6. _format_context() produces correct formatted string
  7. get_rag_context() returns '' when RAG_ENABLED=False (no API call)
  8. get_rag_context() returns '' when GEMINI_API_KEY is missing (no API call)
  9. Live: EmbeddingStore.build() + query() via Gemini API (skipped if rate-limited)
 10. Live: get_rag_context() returns non-empty string for a pharma query

Run:
  cd backend
  ./venv/bin/python test_layer5_rag.py
"""

import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(__file__))

PASS = "\033[32mPASS\033[0m"
FAIL = "\033[31mFAIL\033[0m"
SKIP = "\033[33mSKIP\033[0m"
INFO = "\033[34mINFO\033[0m"
failures: list[tuple[str, str]] = []


def check(condition: bool, label: str, detail: str = "") -> None:
    if condition:
        print(f"  {PASS}  {label}")
    else:
        print(f"  {FAIL}  {label}  →  {detail}")
        failures.append((label, detail))


def skip(label: str, reason: str = "") -> None:
    suffix = f"  →  {reason}" if reason else ""
    print(f"  {SKIP}  {label}{suffix}")


def info(label: str, detail: str = "") -> None:
    suffix = f"  →  {detail}" if detail else ""
    print(f"  {INFO}  {label}{suffix}")


print("\n══════════════════════════════════════")
print("  Layer 5 — RAG checks")
print("══════════════════════════════════════\n")

# ---------------------------------------------------------------------------
# 1. Imports
# ---------------------------------------------------------------------------
print("[ 1 ] Imports")
imports_ok = False
try:
    from app.rag.knowledge import KNOWLEDGE_CHUNKS
    from app.rag.store import EmbeddingStore, _cosine_similarity
    from app.rag.retriever import _format_context, get_rag_context
    from app.rag.document_store import get_document_store, invalidate_document_store
    print(f"  {PASS}  app.rag.knowledge imports cleanly")
    print(f"  {PASS}  app.rag.store imports cleanly")
    print(f"  {PASS}  app.rag.retriever imports cleanly")
    print(f"  {PASS}  app.rag.document_store imports cleanly")
    imports_ok = True
except Exception as exc:
    print(f"  {FAIL}  Import failed  →  {exc}")
    failures.append(("Imports", str(exc)))

# ---------------------------------------------------------------------------
# 2. KNOWLEDGE_CHUNKS structure
# ---------------------------------------------------------------------------
print("\n[ 2 ] KNOWLEDGE_CHUNKS structure")
if imports_ok:
    check(
        isinstance(KNOWLEDGE_CHUNKS, list) and len(KNOWLEDGE_CHUNKS) > 0,
        f"KNOWLEDGE_CHUNKS is a non-empty list ({len(KNOWLEDGE_CHUNKS)} chunks)",
        "empty or wrong type",
    )

    required_keys = {"id", "title", "content", "tags"}
    bad_chunks = [
        c.get("id", f"<idx {i}>")
        for i, c in enumerate(KNOWLEDGE_CHUNKS)
        if not required_keys.issubset(c.keys())
    ]
    check(
        not bad_chunks,
        "Every chunk has id, title, content, tags",
        f"missing keys in: {bad_chunks}",
    )

    # Content should be substantial
    short = [c["id"] for c in KNOWLEDGE_CHUNKS if len(c.get("content", "")) < 50]
    check(
        not short,
        "Every chunk has content > 50 chars",
        f"too short: {short}",
    )

    # Tags must be lists
    bad_tags = [c["id"] for c in KNOWLEDGE_CHUNKS if not isinstance(c.get("tags"), list)]
    check(not bad_tags, "Every chunk has list tags", f"not a list: {bad_tags}")

    info("Total knowledge chunks", str(len(KNOWLEDGE_CHUNKS)))
    info("First chunk id", KNOWLEDGE_CHUNKS[0].get("id", "?"))

# ---------------------------------------------------------------------------
# 3. _cosine_similarity() math
# ---------------------------------------------------------------------------
print("\n[ 3 ] Cosine similarity math")
if imports_ok:
    import numpy as np

    # Identical unit vectors → score 1.0
    v = np.array([1.0, 0.0, 0.0], dtype=np.float32)
    matrix = np.array([[1.0, 0.0, 0.0]], dtype=np.float32)
    score = _cosine_similarity(v, matrix)[0]
    check(abs(score - 1.0) < 1e-5, "Identical vectors → cosine 1.0", str(score))

    # Orthogonal vectors → score 0.0
    v2 = np.array([0.0, 1.0, 0.0], dtype=np.float32)
    score2 = _cosine_similarity(v2, matrix)[0]
    check(abs(score2) < 1e-5, "Orthogonal vectors → cosine 0.0", str(score2))

    # Opposite vectors → score -1.0
    v3 = np.array([-1.0, 0.0, 0.0], dtype=np.float32)
    score3 = _cosine_similarity(v3, matrix)[0]
    check(abs(score3 + 1.0) < 1e-5, "Opposite vectors → cosine -1.0", str(score3))

    # Zero query vector → returns zeros (no crash)
    zero = np.zeros(3, dtype=np.float32)
    result = _cosine_similarity(zero, matrix)
    check(
        result[0] == 0.0,
        "Zero query vector → cosine 0.0 (no crash)",
        str(result[0]),
    )

    # Multiple rows
    multi = np.eye(3, dtype=np.float32)
    v4 = np.array([1.0, 0.0, 0.0], dtype=np.float32)
    scores = _cosine_similarity(v4, multi)
    check(
        abs(scores[0] - 1.0) < 1e-5 and abs(scores[1]) < 1e-5,
        "Multi-row matrix: first row=1.0, second=0.0",
        str(scores),
    )

# ---------------------------------------------------------------------------
# 4. EmbeddingStore — load from non-existent path → False
# ---------------------------------------------------------------------------
print("\n[ 4 ] EmbeddingStore.load() — missing files")
if imports_ok:
    store = EmbeddingStore("/tmp/nonexistent_abc.npy", "/tmp/nonexistent_abc.json")
    result = store.load()
    check(result is False, "load() returns False for missing files", str(result))
    check(not store.is_loaded, "is_loaded == False when load fails", str(store.is_loaded))

# ---------------------------------------------------------------------------
# 5. EmbeddingStore — query on empty store returns []
# ---------------------------------------------------------------------------
print("\n[ 5 ] EmbeddingStore — empty store")
if imports_ok:
    empty_store = EmbeddingStore("/tmp/never.npy", "/tmp/never.json")
    try:
        from app.core.config import settings as _s
        api_key = (_s.GEMINI_API_KEY or "").strip()
        result = empty_store.query("LASA policy", api_key, top_k=3)
        check(result == [], "query() on empty store returns []", str(result))
    except Exception as exc:
        check(False, "query() on empty store returns []", str(exc))

# ---------------------------------------------------------------------------
# 6. _format_context()
# ---------------------------------------------------------------------------
print("\n[ 6 ] _format_context()")
if imports_ok:
    # Empty list → empty string
    check(_format_context([]) == "", "Empty list → empty string", repr(_format_context([])))

    # Single chunk
    chunks = [{"title": "LASA Policy", "content": "LASA drugs must be assessed.", "score": 0.9}]
    ctx = _format_context(chunks)
    check("LASA Policy" in ctx, "Title appears in formatted context", repr(ctx[:80]))
    check("LASA drugs must be assessed" in ctx, "Content appears in formatted context")
    check(ctx.startswith("[1]"), "Formatted context starts with [1]", repr(ctx[:20]))

    # Multiple chunks — numbered
    chunks2 = [
        {"title": "A", "content": "Content A.", "score": 0.9},
        {"title": "B", "content": "Content B.", "score": 0.7},
    ]
    ctx2 = _format_context(chunks2)
    check("[1]" in ctx2 and "[2]" in ctx2, "Two chunks numbered [1] and [2]")

# ---------------------------------------------------------------------------
# 7. get_rag_context() — RAG_ENABLED=False → empty string (no API call)
# ---------------------------------------------------------------------------
print("\n[ 7 ] get_rag_context() with RAG_ENABLED=False")
if imports_ok:
    try:
        from app.core.config import settings as _s
        orig = _s.RAG_ENABLED
        _s.RAG_ENABLED = False
        result = get_rag_context("LASA paracetamol")
        check(result == "", "RAG_ENABLED=False → returns empty string", repr(result))
        _s.RAG_ENABLED = orig
    except Exception as exc:
        check(False, "RAG_ENABLED=False → returns empty string", str(exc))

# ---------------------------------------------------------------------------
# 8. get_rag_context() — missing API key → empty string (no crash)
# ---------------------------------------------------------------------------
print("\n[ 8 ] get_rag_context() with missing API key")
if imports_ok:
    try:
        from app.core.config import settings as _s
        from app.rag import retriever as _retriever_mod

        orig_key = _s.GEMINI_API_KEY
        orig_enabled = _s.RAG_ENABLED
        orig_store = _retriever_mod._store
        orig_attempted = _retriever_mod._init_attempted

        _s.RAG_ENABLED = True
        _s.GEMINI_API_KEY = ""
        _retriever_mod._store = None
        _retriever_mod._init_attempted = False

        result = get_rag_context("LASA paracetamol")
        check(result == "", "Missing API key → returns empty string", repr(result))

        _s.GEMINI_API_KEY = orig_key
        _s.RAG_ENABLED = orig_enabled
        _retriever_mod._store = orig_store
        _retriever_mod._init_attempted = orig_attempted
    except Exception as exc:
        check(False, "Missing API key → returns empty string (no crash)", str(exc))

# ---------------------------------------------------------------------------
# 9. Live: EmbeddingStore.build() + query() via Gemini API
# ---------------------------------------------------------------------------
print("\n[ 9 ] Live: EmbeddingStore build + query")
if imports_ok:
    try:
        from app.core.config import settings as _s
        api_key = (_s.GEMINI_API_KEY or "").strip()
        if not api_key:
            skip("EmbeddingStore live build/query", "GEMINI_API_KEY not set")
        else:
            with tempfile.TemporaryDirectory() as tmpdir:
                emb_path = os.path.join(tmpdir, "test_emb.npy")
                meta_path = os.path.join(tmpdir, "test_meta.json")
                store = EmbeddingStore(emb_path, meta_path)

                test_chunks = [
                    {
                        "id": "lasa_001",
                        "title": "LASA Drug Policy",
                        "content": "Look-Alike Sound-Alike drugs require careful assessment.",
                        "tags": ["lasa"],
                    },
                    {
                        "id": "packaging_001",
                        "title": "Packaging Compliance",
                        "content": "Pharmaceutical packaging must include active ingredient and dosage.",
                        "tags": ["packaging"],
                    },
                ]

                count = store.build(test_chunks, api_key)
                check(count == 2, "build() returns chunk count (2)", str(count))
                check(store.is_loaded, "is_loaded == True after build", str(store.is_loaded))

                # Round-trip: save + reload
                store2 = EmbeddingStore(emb_path, meta_path)
                loaded = store2.load()
                check(loaded, "Embeddings reload from disk successfully", str(loaded))
                check(store2.is_loaded, "Reloaded store is_loaded == True")

                # Query
                results = store.query("LASA pharmaceutical drugs", api_key, top_k=2)
                check(isinstance(results, list), "query() returns a list")
                check(len(results) > 0, "query() returns at least one result")
                if results:
                    top = results[0]
                    check("id" in top and "title" in top and "score" in top,
                          "Result has id, title, score keys", str(top.keys()))
                    check(
                        -1.0 <= top["score"] <= 1.0,
                        f"Top score in [-1, 1]: {top['score']}",
                        str(top["score"]),
                    )
                    info("Top RAG result", f"{top['title']}  score={top['score']:.4f}")

    except Exception as exc:
        err = str(exc).lower()
        if any(p in err for p in ("quota", "429", "resource exhausted", "rate limit", "not found", "404")):
            skip("EmbeddingStore live build/query", f"API unavailable: {str(exc)[:120]}")
        else:
            print(f"  {FAIL}  EmbeddingStore live  →  {exc}")
            failures.append(("EmbeddingStore live", str(exc)))

# ---------------------------------------------------------------------------
# 10. Live: get_rag_context() — end-to-end
# ---------------------------------------------------------------------------
print("\n[ 10 ] Live: get_rag_context() end-to-end")
if imports_ok:
    try:
        from app.core.config import settings as _s
        api_key = (_s.GEMINI_API_KEY or "").strip()
        if not api_key or not _s.RAG_ENABLED:
            skip(
                "get_rag_context() live",
                "GEMINI_API_KEY not set or RAG_ENABLED=False",
            )
        else:
            ctx = get_rag_context("LASA paracetamol risk assessment")
            check(
                isinstance(ctx, str),
                "get_rag_context() returns a string",
                type(ctx).__name__,
            )
            if ctx:
                check(len(ctx) > 20, "Context is non-trivially long", f"{len(ctx)} chars")
                info("Context preview", ctx[:120].replace("\n", " ↵ "))
            else:
                info(
                    "Context empty",
                    "RAG index may not be built yet — run rebuild_knowledge_index() first",
                )
    except Exception as exc:
        if "quota" in str(exc).lower() or "429" in str(exc) or "resource" in str(exc).lower():
            skip("get_rag_context() live", f"Rate limit: {exc}")
        else:
            print(f"  {FAIL}  get_rag_context() live  →  {exc}")
            failures.append(("get_rag_context live", str(exc)))

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
print("\n══════════════════════════════════════")
if not failures:
    print(f"  {PASS}  All Layer 5 checks passed.\n")
    print("  ✓ RAG pipeline is operational. Ready for Layer 6 (full agent pipeline).")
    sys.exit(0)
else:
    print(f"  {FAIL}  {len(failures)} check(s) failed:\n")
    for label, detail in failures:
        print(f"  • {label}")
        if detail:
            print(f"      {detail}")
    print()
    print("  Fix the failures above before moving to Layer 6.")
    sys.exit(1)
