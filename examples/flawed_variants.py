"""One realistic flawed variant per sample task.

Each variant is the kind of solution a capable model actually produces:
mostly right, with one specific defect that the visible examples in the
task prompt do not expose. The hidden tests exist to catch exactly these.
Used by run_mutation_check.py and by the test suite.
"""

FLAWED_VARIANTS = {
    # Loop ends before the final candidate position is checked.
    "binary-search": (
        "def binary_search(arr, target):\n"
        "    lo, hi = 0, len(arr) - 1\n"
        "    while lo < hi:\n"
        "        mid = (lo + hi) // 2\n"
        "        if arr[mid] == target:\n"
        "            return mid\n"
        "        if arr[mid] < target:\n"
        "            lo = mid + 1\n"
        "        else:\n"
        "            hi = mid - 1\n"
        "    return -1\n"
    ),
    # Lowercases and strips spaces but forgets punctuation.
    "palindrome-normalized": (
        "def is_palindrome(s):\n"
        "    cleaned = s.lower().replace(' ', '')\n"
        "    return cleaned == cleaned[::-1]\n"
    ),
    # Merges in input order without sorting first.
    "merge-intervals": (
        "def merge_intervals(intervals):\n"
        "    if not intervals:\n"
        "        return []\n"
        "    merged = [list(intervals[0])]\n"
        "    for start, end in intervals[1:]:\n"
        "        if start <= merged[-1][1]:\n"
        "            merged[-1][1] = max(merged[-1][1], end)\n"
        "        else:\n"
        "            merged.append([start, end])\n"
        "    return merged\n"
    ),
    # Checks % 3 before % 15, so 15, 30, ... come out as 'Fizz'.
    "fizzbuzz-range": (
        "def fizzbuzz(n):\n"
        "    out = []\n"
        "    for i in range(1, n + 1):\n"
        "        if i % 3 == 0:\n"
        "            out.append('Fizz')\n"
        "        elif i % 5 == 0:\n"
        "            out.append('Buzz')\n"
        "        else:\n"
        "            out.append(str(i))\n"
        "    return out\n"
    ),
    # Never strips punctuation, so 'cat,' and 'cat' count separately.
    "word-frequency": (
        "def word_frequencies(text):\n"
        "    counts = {}\n"
        "    for raw in text.split():\n"
        "        word = raw.lower()\n"
        "        if word:\n"
        "            counts[word] = counts.get(word, 0) + 1\n"
        "    return counts\n"
    ),
    # Flattens only one level deep.
    "flatten-nested": (
        "def flatten(items):\n"
        "    out = []\n"
        "    for item in items:\n"
        "        if isinstance(item, list):\n"
        "            out.extend(item)\n"
        "        else:\n"
        "            out.append(item)\n"
        "    return out\n"
    ),
    # Adds every symbol, ignoring subtractive pairs like IV and IX.
    "roman-to-int": (
        "def roman_to_int(s):\n"
        "    values = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}\n"
        "    return sum(values[ch] for ch in s)\n"
    ),
    # Splits the message at the first space and keeps only one word of it.
    "parse-log-line": (
        "def parse_log_line(line):\n"
        "    parts = line.strip().split(' ')\n"
        "    if len(parts) < 4 or 'T' not in parts[0]:\n"
        "        return None\n"
        "    return {'timestamp': parts[0], 'level': parts[1], 'service': parts[2], 'message': parts[3]}\n"
    ),
    # Never applies the cap.
    "retry-delays": (
        "def retry_delays(base_seconds, max_retries, cap_seconds):\n"
        "    delays = []\n"
        "    delay = base_seconds\n"
        "    for _ in range(max_retries):\n"
        "        delays.append(delay)\n"
        "        delay *= 2\n"
        "    return delays\n"
    ),
    # Validates id and birth_date but never checks gender.
    "validate-patient-record": (
        "def validate_patient(record):\n"
        "    errors = []\n"
        "    if not isinstance(record, dict):\n"
        "        return ['record must be an object']\n"
        "    rid = record.get('id')\n"
        "    if not isinstance(rid, str) or not rid.strip():\n"
        "        errors.append('id is required and must be a non-empty string')\n"
        "    bd = record.get('birth_date')\n"
        "    if not isinstance(bd, str) or len(bd) < 10 or not bd[:4].isdigit() or bd.count('-') != 2:\n"
        "        errors.append('birth_date must look like YYYY-MM-DD')\n"
        "    return errors\n"
    ),
}
