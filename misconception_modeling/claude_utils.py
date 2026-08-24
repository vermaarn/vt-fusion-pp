"""Shared Claude API helpers: client, vision blocks, structured calls, caching."""

import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import anthropic

import config

_client = None


def client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        # Reads ANTHROPIC_API_KEY (or an `ant auth login` profile) from the env.
        _client = anthropic.Anthropic()
    return _client


def image_block(url: str) -> dict:
    """The stimulus images are public S3 URLs, so pass them by URL."""
    return {"type": "image", "source": {"type": "url", "url": url}}


def structured_call(content_blocks, output_model, system=None):
    """One vision request with a pydantic-validated structured output.

    `content_blocks` is the user-message content list; `output_model` is a
    pydantic BaseModel class. Retries on rate limits / 5xx beyond the SDK's
    own retries.
    """
    last_err = None
    for attempt in range(config.MAX_RETRIES):
        try:
            kwargs = dict(
                model=config.MODEL,
                max_tokens=config.MAX_TOKENS,
                messages=[{"role": "user", "content": content_blocks}],
                output_format=output_model,
            )
            if system:
                kwargs["system"] = system
            response = client().messages.parse(**kwargs)
            if response.stop_reason == "refusal":
                raise RuntimeError(f"refusal: {response.stop_details}")
            return response.parsed_output
        except (anthropic.RateLimitError, anthropic.InternalServerError) as e:
            last_err = e
            time.sleep(10 * (attempt + 1))
        except anthropic.APIConnectionError as e:
            last_err = e
            time.sleep(5)
    raise last_err


def load_jsonl(path: Path) -> dict:
    """Load a jsonl cache file keyed by record['key']."""
    done = {}
    if path.exists():
        with open(path) as f:
            for line in f:
                if line.strip():
                    rec = json.loads(line)
                    done[rec["key"]] = rec
    return done


def run_cached(targets, path: Path, worker, limit=None):
    """Run `worker(target) -> dict` over targets, appending results to a jsonl
    cache at `path`. Targets whose target['key'] is already cached are skipped,
    so the stage is restartable. Returns all records (cached + new).
    """
    done = load_jsonl(path)
    todo = [t for t in targets if t["key"] not in done]
    if limit is not None:
        todo = todo[:limit]
    print(f"{len(done)} cached, {len(todo)} to run -> {path.name}")

    with open(path, "a") as f, ThreadPoolExecutor(max_workers=config.MAX_WORKERS) as ex:
        futures = {ex.submit(worker, t): t for t in todo}
        for i, fut in enumerate(as_completed(futures), 1):
            t = futures[fut]
            try:
                rec = fut.result()
            except Exception as e:
                print(f"  FAILED {t['key']}: {e}")
                continue
            f.write(json.dumps(rec) + "\n")
            f.flush()
            done[rec["key"]] = rec
            if i % 10 == 0 or i == len(todo):
                print(f"  {i}/{len(todo)} done")
    return done
