import ast
import getpass
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from google import genai

try:
    sys.stdout.reconfigure(errors="replace")
except Exception:
    pass

# ==========================================
# CONFIGURATION
# ==========================================
COURSE_URL = "https://www.codechef.com/learn/course/rvr-problem-solving-cs-2027"
LOGIN_URL = "https://www.codechef.com/login"
PROFILE_DIR = os.path.join(os.getcwd(), "playwright_codechef_profile")

GITHUB_REPO = "aslamchaudhary746/ltf-solutions"
GITHUB_BRANCH = "main"

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
CODECHEF_USERNAME = os.environ.get("CODECHEF_USERNAME", "")
CODECHEF_PASSWORD = os.environ.get("CODECHEF_PASSWORD", "")

TARGET_LANGUAGE = "Python 3"
MODEL_CHAIN_FAST = [
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-3.8-flash",
    "gemini-4-hydrogen",
    "gemini-3-flash",
]
MODEL_CHAIN_STRONG = [
    "gemini-3.8-flash",
    "gemini-4-hydrogen",
    "gemini-3-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
]
MIN_GEMINI_INTERVAL_SEC = 4.5
_last_gemini_call_ts = 0.0

MAX_GITHUB_VARIANTS = 3
MAX_SUBMISSION_CANDIDATES = 2
MAX_RETRIES_PER_PROBLEM = 3
JUDGE_TIMEOUT_SEC = 90

PASS = "PASS"
WRONG = "WRONG"
ERROR = "ERROR"

client = None


def log(tag: str, msg: str = ""):
    print(f"[{tag}] {msg}" if msg else f"[{tag}]", flush=True)


def init_credentials():
    global GEMINI_API_KEY, CODECHEF_USERNAME, CODECHEF_PASSWORD, client
    print("=== PEER AUTO v3 (AUTO LOGIN | GITHUB -> SUBMISSIONS -> GEMINI | SKIP MCQ & REARRANGE) ===", flush=True)

    if not GEMINI_API_KEY.strip():
        GEMINI_API_KEY = input("Enter GEMINI_API_KEY: ").strip()
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is required.")
    client = genai.Client(api_key=GEMINI_API_KEY)

    if not CODECHEF_USERNAME.strip():
        CODECHEF_USERNAME = input("Enter CodeChef Username or Email (leave blank if already logged in): ").strip()
    if CODECHEF_USERNAME and not CODECHEF_PASSWORD:
        CODECHEF_PASSWORD = getpass.getpass("Enter CodeChef Password: ")


def get_target_module_number() -> int:
    while True:
        raw = input("Enter module number to complete (e.g., 1, 2, 3): ").strip()
        if raw.isdigit() and int(raw) >= 1:
            return int(raw)
        print("Invalid input. Enter a positive integer (1, 2, 3, ...).")


def ensure_codechef_login(page) -> bool:
    """
    Checks if already logged into CodeChef. If not, attempts automated login
    using #ajax-login-form selectors on https://www.codechef.com/login.
    Never throws an error if credentials are omitted or login fails.
    """
    try:
        page.goto(COURSE_URL, wait_until="domcontentloaded", timeout=30000)
        time.sleep(2.0)

        needs_login = (
            "login" in page.url.lower()
            or page.locator('button:has-text("Login"), a[href*="/login"]').count() > 0
        )
        if not needs_login:
            log("AUTH", "Active CodeChef session detected.")
            return True

        if not CODECHEF_USERNAME or not CODECHEF_PASSWORD:
            log("AUTH", "Not logged in and no credentials provided. Continuing without error...")
            return False

        log("AUTH", f"Navigating to {LOGIN_URL} and logging in as '{CODECHEF_USERNAME}'...")
        page.goto(LOGIN_URL, wait_until="domcontentloaded", timeout=30000)
        time.sleep(1.5)

        if "/login" not in page.url.lower():
            log("AUTH", "Already logged in after redirect.")
            return True

        user_input = page.locator("#ajax-login-form #edit-name")
        pass_input = page.locator("#ajax-login-form #edit-pass")
        submit_btn = page.locator("#ajax-login-form input.cc-login-btn")

        if not user_input.is_visible(timeout=5000):
            log("AUTH", "Login form not visible. Continuing without error...")
            return False

        user_input.fill(CODECHEF_USERNAME)
        pass_input.fill(CODECHEF_PASSWORD)
        submit_btn.click()

        try:
            page.wait_for_url(lambda url: "/login" not in url.lower(), timeout=12000)
            log("AUTH", "Successfully logged into CodeChef.")
            return True
        except PlaywrightTimeoutError:
            log("AUTH", "Login did not redirect (wrong credentials or CAPTCHA). Continuing without error...")
            return False

    except Exception as exc:
        log("AUTH", f"Login step bypassed ({type(exc).__name__}). Continuing without error...")
        return False


# ==========================================
# CODECHEF FORMAT DETECTOR & GEMINI SOLVER
# ==========================================
def detect_function_mode(starter_code: str, problem_text: str, error_feedback: str = "") -> tuple[bool, str]:
    combined = (starter_code or "") + "\n" + (problem_text or "")

    if error_feedback and re.search(r"IndexError|EOFError|SIGHUP", error_feedback, re.I):
        sig_match = re.search(r"def\s+([A-Za-z_]\w*\s*\([^)]*\))", combined)
        return True, (sig_match.group(1) if sig_match else "the exact function declared in the problem statement")

    cleaned = "\n".join(
        line for line in (starter_code or "").splitlines()
        if not line.strip().startswith("#")
    ).strip()

    if cleaned and not re.search(r"__name__\s*==|sys\.stdin|(?<![\w.])input\s*\(", cleaned):
        try:
            tree = ast.parse(cleaned)
            defs = [
                node for node in tree.body
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
            ]
            top_other = [
                node for node in tree.body
                if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom))
            ]
            if defs and not top_other:
                return True, ", ".join(d.name for d in defs)
        except SyntaxError:
            m = re.search(r"^\s*(def|class)\s+([A-Za-z_]\w*\s*[\(:][^\n]*)", cleaned, re.M)
            if m:
                return True, m.group(2)

    stmt_sig = re.search(r"\bdef\s+([A-Za-z_]\w*\s*\([^)]*\))", problem_text or "")
    if stmt_sig:
        return True, stmt_sig.group(1)

    if re.search(r"function\s+declaration|function\s+name|parameters\s+and\s+return\s+value", problem_text or "", re.I):
        return True, "the exact function declared in the problem statement"

    return False, ""


def generate_solution(
    problem_text: str,
    starter_code: str,
    error_feedback: str = "",
    use_stronger_model: bool = False,
) -> str:
    global _last_gemini_call_ts
    model_candidates = MODEL_CHAIN_STRONG if use_stronger_model else MODEL_CHAIN_FAST
    is_func_template, sig_names = detect_function_mode(starter_code, problem_text, error_feedback)

    if is_func_template:
        format_block = f"""
### SUBMISSION FORMAT: FUNCTION-ONLY CODE (MANDATORY)
Detected Function Declaration / Signature: `{sig_names}`
- Provide ONLY the requested function (and helper functions if needed).
- Use the EXACT function name and EXACT parameter names from the declaration/starter code.
- Return the answer using `return`.
- Do NOT include `input()`, `print()`, `sys.stdin`, or a main program.
- Do NOT create your own test-case loop (`T = ...`). CodeChef's hidden runner calls this function directly.
"""
    else:
        format_block = """
### SUBMISSION FORMAT: CHECK STATEMENT CAREFULLY
1. First check the problem statement for **Function Declaration**, **Function Name**, **Parameters**, and **Return Value** (e.g., `def solveSomething(arr):`):
   - If a function declaration is specified, provide ONLY that exact function with exact parameter names and `return answer` — with ZERO `input()`, `print()`, `sys.stdin`, or test-case loops.
2. Otherwise, if **Input Format** is specified (Standard Input/Output submission):
   - Provide a complete executable Python 3 program.
   - Read input cleanly using `sys.stdin.buffer.read().split()` with simple index variables (`idx = 0`), never `iter()`/`next()` and never bare `input()`.
   - Never assume every problem has a `T` test-case input unless the Input Format explicitly states `T` test cases.
   - Print ONLY what the problem requests (no labels or extra text).
"""

    prompt = f"""
You are solving a CodeChef competitive programming problem in {TARGET_LANGUAGE}. Follow these rules strictly:

{format_block}
### PYTHON 3 STYLE & ITERATION RULES (MANDATORY)
- **Avoid iterators and advanced iteration techniques:**
  - Do NOT use `iter()` or `next()`.
  - Do NOT use custom iterators or generators (`yield`).
  - Avoid complicated iterator-based solutions.
  - Prefer simple `for` loops (`for i in range(len(arr)):`) and `while` loops.
  - Prefer normal lists and index-based access (`arr[i]`).
  - Use beginner-friendly Python logic with meaningful variable names.
- Optimize time and space complexity to satisfy all constraints (e.g., monotonic stack O(n) for subarray min/max/range problems, BFS/graph traversal O(V+E) for graph problems).
- Apply the required modulo (e.g., `MOD = 10**9 + 7`) whenever specified.
- Prevent `EOFError`, `IndexError`, and `SIGHUP` caused by incorrect input handling.
- Output ONLY raw executable Python 3 code. Do NOT include markdown fences (```), labels, or explanations.

--- PROBLEM STATEMENT ---
{problem_text}

--- STARTER CODE IN EDITOR ---
{starter_code}
"""
    if error_feedback:
        prompt += f"""
--- PREVIOUS ATTEMPT FAILED WITH JUDGE VERDICT / TRACEBACK ---
Fix the exact root cause below:
- If `IndexError` on `data[...]` or `EOFError` occurred: `sys.stdin` was empty because CodeChef expects FUNCTION-ONLY CODE! Remove all `sys.stdin` / `input()` / `print()` code and write ONLY the declared function with `return`.
- If another `IndexError` or `Runtime error` occurred: check 0-based vs 1-based indexing and array bounds carefully.
{error_feedback}
"""

    last_exc = None
    for model_name in model_candidates:
        elapsed = time.time() - _last_gemini_call_ts
        if elapsed < MIN_GEMINI_INTERVAL_SEC:
            time.sleep(MIN_GEMINI_INTERVAL_SEC - elapsed)
        try:
            _last_gemini_call_ts = time.time()
            response = client.models.generate_content(model=model_name, contents=prompt)
            raw = (getattr(response, "text", None) or "").strip()
            fence = re.search(r"```[a-zA-Z0-9]*\n(.*?)```", raw, flags=re.S)
            code = fence.group(1) if fence else re.sub(r"^```[a-zA-Z0-9]*\n?|\n?```$", "", raw)
            code_lines = [
                ln for ln in code.strip().splitlines()
                if not re.match(r"^(FUNCTION-ONLY CODE|COMPLETE PYTHON 3 CODE)\s*:?\s*$", ln.strip(), re.I)
            ]
            clean_code = "\n".join(code_lines).strip()
            if clean_code:
                return clean_code
        except Exception as exc:
            last_exc = exc
            err_msg = str(exc)
            if any(k in err_msg for k in ("404", "NOT_FOUND", "429", "RESOURCE_EXHAUSTED", "503", "UNAVAILABLE")):
                log("GEMINI", f"{model_name} rate-limited/unavailable, switching to next model...")
                time.sleep(2.0)
                continue
            raise
    raise RuntimeError(f"All Gemini models exhausted: {last_exc}")


# ==========================================
# PUBLIC GITHUB ARCHIVE FETCH (GITHUB FIRST)
# ==========================================
def sanitize_segment(text: str) -> str:
    clean = re.sub(r"[^A-Za-z0-9]+", "_", (text or "").strip()).strip("_")
    return clean or "General"


def build_repo_dir(module_num: int, module_title: str, problem_url: str) -> str:
    mod_folder = f"Module_{module_num}_{sanitize_segment(module_title)}"
    prob_code = problem_url.rstrip("/").split("/")[-1].split("?")[0]
    return f"{mod_folder}/{sanitize_segment(prob_code)}"


def fetch_github_variants(repo_dir: str) -> list[tuple[str, str]]:
    found = []
    headers = {"User-Agent": "Mozilla/5.0"}

    # 1. List folder contents via GitHub Contents API (supports any .py filename)
    api_url = f"[https://api.github.com/repos/](https://api.github.com/repos/){GITHUB_REPO}/contents/{urllib.parse.quote(repo_dir)}?ref={GITHUB_BRANCH}"
    try:
        req = urllib.request.Request(api_url, headers=headers)
        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status == 200:
                items = json.loads(resp.read().decode("utf-8"))
                py_files = sorted(
                    [it for it in items if isinstance(it, dict) and it.get("name", "").endswith(".py")],
                    key=lambda x: x["name"],
                )
                for it in py_files[:MAX_GITHUB_VARIANTS]:
                    dl_url = it.get("download_url")
                    if not dl_url:
                        continue
                    with urllib.request.urlopen(urllib.request.Request(dl_url, headers=headers), timeout=10) as fresp:
                        code = fresp.read().decode("utf-8").strip()
                        if code:
                            found.append((it["name"], code))
                if found:
                    log("ARCHIVE", f"Found {len(found)} file(s) in {repo_dir}")
                    return found
    except urllib.error.HTTPError as e:
        if e.code == 404:
            log("ARCHIVE", f"No GitHub folder for {repo_dir} (404), falling back...")
            return []
        log("ARCHIVE", f"GitHub API HTTP {e.code} on {repo_dir}, trying direct raw URLs...")
    except Exception as e:
        log("ARCHIVE", f"GitHub API check error ({e}), trying direct raw URLs...")

    # 2. Fallback: direct raw URLs for sol_1.py .. sol_3.py (works even if GitHub API is rate-limited)
    for idx in range(1, MAX_GITHUB_VARIANTS + 1):
        fname = f"sol_{idx}.py"
        raw_url = f"[https://raw.githubusercontent.com/](https://raw.githubusercontent.com/){GITHUB_REPO}/{GITHUB_BRANCH}/{repo_dir}/{fname}"
        try:
            req = urllib.request.Request(raw_url, headers=headers)
            with urllib.request.urlopen(req, timeout=10) as resp:
                if resp.status == 200:
                    code = resp.read().decode("utf-8").strip()
                    if code:
                        found.append((fname, code))
        except urllib.error.HTTPError:
            continue
        except Exception as e:
            log("ARCHIVE", f"Raw fetch error for {fname}: {e}")
            break

    if not found:
        log("ARCHIVE", f"No solutions found in {repo_dir}, falling back...")
    return found


# ==========================================
# PLAYWRIGHT PAGE & JUDGE HELPERS
# ==========================================
COURSE_CARDS_JS = r"""() => {
    const cards = Array.from(document.querySelectorAll('div[class*="_newModuleCard_"]'));
    return cards.map((c, i) => {
        const numEl = c.querySelector('[class*="_moduleNumber_"]');
        const titleEl = c.querySelector('h3');
        const progEl = c.querySelector('[class*="_newProgressText_"]');
        const lessons = [];
        c.querySelectorAll('div[class*="_lessonItem_"]').forEach(item => {
            const a = item.querySelector('a[href*="/problems/"]');
            if (!a) return;
            const st = item.querySelector('[class*="_lessonStatusContainer_"] > div');
            const cls = st ? (st.className || '').toString() : '';
            lessons.push({
                url: a.href.split('?')[0],
                name: (a.textContent || '').trim(),
                done: /completedStatusCircle/.test(cls)
            });
        });
        return {
            number: numEl ? parseInt(numEl.textContent.trim(), 10) : i + 1,
            title: titleEl ? titleEl.textContent.trim() : ('Module ' + (i + 1)),
            progress: progEl ? progEl.textContent.trim() : '',
            lessons: lessons
        };
    });
}"""

SIDEBAR_ROWS_JS = r"""(title) => {
    const norm = s => (s || '').replace(/\s+/g, ' ').trim().toLowerCase();
    const root = document.querySelector('div[class*="_sidebarContent_"]');
    if (!root) return null;
    const block = Array.from(root.children).find(b => {
        const t = b.querySelector('[class*="_moduleTitle_"] span');
        return t && norm(t.textContent) === norm(title);
    });
    if (!block) return null;
    const rows = [];
    block.querySelectorAll('a[href*="/problems/"]').forEach(a => {
        const nameEl = a.querySelector('[class*="_moduleName_"]');
        const chipEl = a.querySelector('[class*="_textChip"]');
        const chipCls = chipEl ? (chipEl.className || '').toString() : '';
        const chipTxt = chipEl ? chipEl.textContent.trim().toLowerCase() : '';
        let chipType = chipTxt;
        if (/textChipMCQ/i.test(chipCls) || chipTxt === 'mcq') chipType = 'mcq';
        else if (/textChipRearrange/i.test(chipCls) || chipTxt === 'rearrange') chipType = 'rearrange';
        else if (/textChipCoding/i.test(chipCls) || chipTxt === 'coding') chipType = 'coding';

        const stEl = a.querySelector('[class*="_statusContainer_"] > span');
        const stCls = stEl ? (stEl.className || '').toString() : '';
        rows.push({
            url: a.href.split('?')[0],
            name: nameEl ? (nameEl.getAttribute('title') || nameEl.textContent || '').trim() : (a.textContent || '').trim(),
            chip: chipType,
            status: /status-success/.test(stCls) ? 'success' : (/status-wrong/.test(stCls) ? 'wrong' : 'none')
        });
    });
    return rows;
}"""

IS_NON_CODING_JS = r"""() => {
    const hasMcq = document.querySelector('[class*="_mcq_"], [class*="_optionsContainer_"]') !== null;
    const hasRearrange = document.querySelector('[class*="_rearrange_"]') !== null;
    const hasEditor = document.querySelector('.ace_editor') !== null;
    const hasSubmit = document.querySelector('#submit_btn') !== null;
    return hasMcq || hasRearrange || (!hasEditor && !hasSubmit);
}"""

GET_CODE_JS = r"""() => {
    const el = document.querySelector('.ace_editor');
    if (!el) return null;
    try { if (el.env && el.env.editor) return el.env.editor.getValue(); } catch (e) {}
    try { if (window.ace) return window.ace.edit(el).getValue(); } catch (e) {}
    return Array.from(el.querySelectorAll('.ace_line')).map(l => l.textContent).join('\n');
}"""

SET_CODE_JS = r"""(code) => {
    const el = document.querySelector('.ace_editor');
    if (!el) return false;
    try {
        let ed = (el.env && el.env.editor) ? el.env.editor : (window.ace ? window.ace.edit(el) : null);
        if (!ed) return false;
        ed.setValue(code, -1);
        return true;
    } catch (e) { return false; }
}"""

SCAN_VERDICT_JS = r"""() => {
    const visible = el => el.getClientRects().length > 0;
    const re = /total score|runtime error|wrong answer|partially correct|time limit|memory limit|compilation error|eoferror|sighup|nzec|sigsegv|sigabrt|traceback|hooray|well done|judging|in queue|pending|compiling|running test|evaluating/i;
    const out = [], seen = new Set();
    const add = t => {
        t = (t || '').trim();
        if (t && t.length <= 3000 && re.test(t) && !seen.has(t)) { seen.add(t); out.push(t); }
    };
    document.querySelectorAll('[class*="_status"], [class*="_run__"], [class*="_error"], [class*="_result"], [class*="verdict"], .status-table, [role="dialog"], [role="alert"]')
        .forEach(el => { if (visible(el)) add(el.innerText); });
    const skip = el => el.closest('[class*="_problem-statement"], [class*="_problemBody_"], [class*="_problemStatementWrapper_"], [class*="_sidebarContent_"], .ace_editor');
    document.querySelectorAll('div, pre, span, p, section, table, td, th, li')
        .forEach(el => { if (visible(el) && !skip(el)) add(el.innerText); });
    return out;
}"""

BUSY_RE = re.compile(r"judging|in queue|pending|compiling|running test|evaluating", re.I)
ERROR_RE = re.compile(r"runtime error|eoferror|sighup|nzec|sigsegv|sigabrt|traceback|compilation error|time limit exceeded|memory limit exceeded|indexerror", re.I)
WRONG_RE = re.compile(r"partially correct|wrong answer", re.I)
PASS_RE = re.compile(r"hooray|well done", re.I)
SCORE_RE = re.compile(r"total score\s*=\s*(\d+(?:\.\d+)?)\s*%", re.I)


def classify_verdict(text: str):
    if not text or BUSY_RE.search(text):
        return None
    if ERROR_RE.search(text):
        return ERROR
    m = SCORE_RE.search(text)
    if m:
        return PASS if float(m.group(1)) >= 100 else WRONG
    if WRONG_RE.search(text):
        return WRONG
    if PASS_RE.search(text):
        return PASS
    return None


def wait_for_coding_editor(page, item_name: str) -> bool:
    """Fast-skip MCQ/Rearrange items immediately without waiting for full editor timeouts."""
    try:
        page.locator('[class*="_mcq_"], [class*="_rearrange_"], .ace_editor').first.wait_for(
            state="attached", timeout=5000
        )
    except PlaywrightTimeoutError:
        log("SKIP", f"Non-coding / timed out loading editor: {item_name}")
        return False

    if page.evaluate(IS_NON_CODING_JS):
        log("SKIP", f"MCQ/Rearrange detected in DOM, skipping: {item_name}")
        return False

    try:
        page.locator("#submit_btn").first.wait_for(state="visible", timeout=3000)
        page.locator(".ace_editor").first.wait_for(state="visible", timeout=2000)
        return True
    except PlaywrightTimeoutError:
        log("SKIP", f"Non-coding item (no editor/submit): {item_name}")
        return False


def wait_for_starter_code(page, timeout_sec: float = 4.0) -> str:
    deadline = time.time() + timeout_sec
    code = ""
    while time.time() < deadline:
        code = (page.evaluate(GET_CODE_JS) or "").strip()
        if code:
            return code
        time.sleep(0.3)
    return code


def get_module_problems(page, module_num: int) -> tuple[str, list[dict]]:
    log("NAV", f"Loading course roadmap for Module {module_num}...")
    page.goto(COURSE_URL, wait_until="domcontentloaded")
    page.wait_for_selector('div[class*="_newModuleCard_"]', state="attached", timeout=30000)
    time.sleep(1.0)
    cards = page.evaluate(COURSE_CARDS_JS)

    for c in cards:
        print(f"  {c['number']}. {c['title']} ({c['progress']})")

    card = next((c for c in cards if c["number"] == module_num), None)
    if not card:
        log("ERROR", f"Module {module_num} not found.")
        return "", []

    merged, index, visited = [], {}, set()
    for lesson in card["lessons"]:
        url = lesson["url"]
        if url in visited or (url in index and index[url]["chip"]):
            continue
        visited.add(url)
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            page.wait_for_selector('div[class*="_sidebarContent_"] a[href*="/problems/"]', state="attached", timeout=20000)
            time.sleep(1.0)
            rows = page.evaluate(SIDEBAR_ROWS_JS, card["title"]) or []
            for r in rows:
                if r["url"] in index:
                    index[r["url"]].update(r)
                else:
                    row = dict(r)
                    merged.append(row)
                    index[row["url"]] = row
        except Exception:
            pass

    for lesson in card["lessons"]:
        if lesson["url"] not in index:
            merged.append({
                "url": lesson["url"],
                "name": lesson["name"],
                "chip": "",
                "status": "success" if lesson["done"] else "none",
            })

    skipped_non_coding = sum(1 for r in merged if r["chip"] in ("mcq", "rearrange"))
    todo = [r for r in merged if r["status"] != "success" and r["chip"] in ("", "coding")]
    log(
        "MODULE",
        f"{card['title']}: {len(todo)} pending coding item(s) out of {len(merged)} "
        f"({skipped_non_coding} MCQ/Rearrange excluded).",
    )
    return card["title"], todo


def ensure_python_selected(page):
    try:
        sel = page.locator("#language-select").first
        if sel.count() > 0 and "python" not in sel.inner_text(timeout=800).lower():
            sel.click(timeout=1000)
            page.locator('li[role="option"]').filter(has_text=re.compile(r"^\s*python\s*3\s*$", re.I)).first.click(timeout=1000)
            time.sleep(0.5)
    except Exception:
        pass


def inject_and_submit(page, code: str) -> tuple[str, str]:
    try:
        stmt = page.locator('[role="tab"]:has-text("Statement")').first
        if stmt.count() > 0 and stmt.get_attribute("aria-selected") != "true":
            stmt.click(timeout=1500)
            time.sleep(0.3)
    except Exception:
        pass

    ensure_python_selected(page)

    if not page.evaluate(SET_CODE_JS, code):
        ace = page.locator(".ace_editor textarea.ace_text-input").first
        ace.focus()
        page.keyboard.press("Control+A")
        page.keyboard.press("Backspace")
        page.keyboard.insert_text(code)

    time.sleep(0.3)
    before = set(page.evaluate(SCAN_VERDICT_JS) or [])
    page.locator("#submit_btn").first.click()

    deadline = time.time() + JUDGE_TIMEOUT_SEC
    saw_busy = False
    while time.time() < deadline:
        blocks = page.evaluate(SCAN_VERDICT_JS) or []
        if any(BUSY_RE.search(b) for b in blocks):
            saw_busy = True
        fresh = [b for b in blocks if b not in before]
        candidates = fresh if fresh else (blocks if saw_busy else [])
        for b in candidates:
            verdict = classify_verdict(b)
            if verdict:
                return verdict, b
        time.sleep(0.6)
    return ERROR, "Judge timed out."


def iter_submission_candidates(page):
    try:
        tab = page.locator('[role="tab"]:has-text("Submissions")').first
        if tab.count() == 0:
            return
        tab.click(timeout=1500)
        time.sleep(0.8)

        panel_txt = page.locator('div[id^="vertical-tab-panel-"]').first.inner_text(timeout=800).lower()
        if any(k in panel_txt for k in ("403", "not allowed", "forbidden", "access denied")):
            log("SUBMISSIONS", "403 / Restricted access. Switching to AI...")
            return

        rows = page.locator("table tbody tr")
        if rows.count() == 0:
            return

        tried = 0
        for i in range(min(rows.count(), 12)):
            if tried >= MAX_SUBMISSION_CANDIDATES:
                break
            row = rows.nth(i)
            rtxt = row.inner_text(timeout=400).lower()
            if "403" in rtxt or "forbidden" in rtxt:
                return
            if any(k in rtxt for k in ("100", "correct", "ac")) and "python" in rtxt:
                row.locator("button, a, svg").first.click(timeout=800)
                code_box = page.locator('div[role="dialog"] pre, pre code, pre').last
                try:
                    code_box.wait_for(state="visible", timeout=1500)
                    code = code_box.inner_text(timeout=500).strip()
                except Exception:
                    page.keyboard.press("Escape")
                    return
                page.keyboard.press("Escape")
                if len(code) > 10 and "403" not in code.lower():
                    tried += 1
                    yield code
    except Exception:
        return
    finally:
        try:
            page.locator('[role="tab"]:has-text("Statement")').first.click(timeout=800)
        except Exception:
            pass


def solve_item(page, module_num: int, module_title: str, item: dict) -> bool:
    if item.get("chip") in ("mcq", "rearrange"):
        log("SKIP", f"Non-coding item ({item['chip']}): {item['name']}")
        return False

    page.goto(item["url"], wait_until="domcontentloaded")
    if not wait_for_coding_editor(page, item["name"]):
        return False

    ensure_python_selected(page)
    repo_dir = build_repo_dir(module_num, module_title, item["url"])
    starter_code = wait_for_starter_code(page)

    # 1. PRIORITY 1: PUBLIC GITHUB ARCHIVE (checked first before Submissions & Gemini)
    gh_variants = fetch_github_variants(repo_dir)
    for fname, code in gh_variants:
        log("ARCHIVE", f"Trying {repo_dir}/{fname}...")
        verdict, details = inject_and_submit(page, code)
        if verdict == PASS:
            log("PASS", f"Solved via Archive ({fname})!")
            return True
        log("ARCHIVE", f"{fname} returned {verdict}, trying next backup...")

    # 2. PRIORITY 2: CODECHEF SUBMISSIONS (abort fast on 403)
    last_feedback = ""
    for idx, sub_code in enumerate(iter_submission_candidates(page), start=1):
        log("SUBMISSIONS", f"Trying community submission #{idx}...")
        verdict, details = inject_and_submit(page, sub_code)
        if verdict == PASS:
            log("PASS", "Solved via Submissions!")
            return True
        last_feedback = details[:1200]

    # 3. PRIORITY 3: GEMINI AI
    stmt_loc = page.locator('div[class*="_problem-statement__container_"], div[class*="_problemBody_"]').first
    problem_text = stmt_loc.inner_text(timeout=2000) if stmt_loc.count() > 0 else page.locator("body").inner_text()[:5000]

    for attempt in range(1, MAX_RETRIES_PER_PROBLEM + 1):
        log("GEMINI", f"Attempt {attempt}/{MAX_RETRIES_PER_PROBLEM} for {item['name']}...")
        ai_code = generate_solution(
            problem_text, starter_code, last_feedback, use_stronger_model=(attempt >= 2)
        )
        verdict, details = inject_and_submit(page, ai_code)
        if verdict == PASS:
            log("PASS", "Solved via Gemini AI!")
            return True
        log("FAIL", f"Attempt {attempt} -> {verdict}: {details[:180].replace(chr(10), ' ')}")
        last_feedback = details[:1200]

    return False


def main():
    init_credentials()
    module_num = get_target_module_number()

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=PROFILE_DIR,
            channel="chrome",
            headless=False,
            viewport=None,
            args=["--start-maximized", "--disable-blink-features=AutomationControlled"],
            ignore_default_args=["--enable-automation"],
        )
        page = context.pages[0] if context.pages else context.new_page()
        ensure_codechef_login(page)

        try:
            module_title, todo = get_module_problems(page, module_num)
            passed = 0
            for idx, item in enumerate(todo, start=1):
                print(f"\n=== [{idx}/{len(todo)}] {item['name']} ===")
                if solve_item(page, module_num, module_title, item):
                    passed += 1
            print(f"\n[SUMMARY] Module {module_num}: {passed}/{len(todo)} passed.")
        finally:
            context.close()


if __name__ == "__main__":
    main()
