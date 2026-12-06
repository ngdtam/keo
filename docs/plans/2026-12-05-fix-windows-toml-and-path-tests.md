# Plan: Fix 4 Windows Path Failures in Baseline Pytest

**Origin:** Routed from `ce-retro` (`2026-12-05`) after verifying all 4 baseline failures still reproduce on Windows (`tests/test_config.py` x2, `tests/test_web_settings.py` x1, `tests/test_youtube_dl.py` x1).

## Diagnosis (Verified on Current Tree)

`src/keo/config.py` already serializes TOML values safely via `json.dumps(value)` in `_render()`. All 4 failures are in **test assertions and test fixtures** that assume POSIX forward slashes:

1. **`tests/test_config.py` (`test_premium_settings_load`, L51):** Builds TOML with `f'cookie_file = "{cookies}"\n...'`. On Windows, `C:\Users\...` contains `\U`, causing `tomllib.loads()` to raise `TOMLDecodeError: Invalid hex value` wrapped in `ConfigError`.
2. **`tests/test_config.py` (`test_concurrent_config_writes_preserve_all_updates`, L186):** Same unescaped `f'cookie_file = "{cookies}"\n...'` TOML literal.
3. **`tests/test_web_settings.py` (`test_cookie_upload_writes_the_file_and_hides_the_bytes`, L97):** Asserts `f'cookie_file = "{stored}"' in config_file.read_text(...)`, while `save_cookie_file()` properly writes `cookie_file = {json.dumps(str(stored))}` (`\\` escaped).
4. **`tests/test_youtube_dl.py` (`test_build_yt_dlp_args_uses_output_template_and_max_length`, L93):** Asserts `out_arg.startswith(str(music_dir) + "/")`, while `build_yt_dlp_args()` joins with `Path` / `os.sep` (`\` on Windows).

## Changes

1. **`tests/test_config.py`**
   - Import `json`.
   - Replace `f'cookie_file = "{cookies}"\n...'` at lines 51 and 186 with `f"cookie_file = {json.dumps(str(cookies))}\n..."`.
2. **`tests/test_web_settings.py`**
   - Import `json`.
   - Replace `assert f'cookie_file = "{stored}"' in ...` at line 97 with `assert f"cookie_file = {json.dumps(str(stored))}" in ...`.
3. **`tests/test_youtube_dl.py`**
   - Import `os`.
   - Replace `assert out_arg.startswith(str(music_dir) + "/")` at line 93 with `assert out_arg.startswith(str(music_dir) + os.sep)`.

## Verification

- Run `uv run pytest tests/test_config.py tests/test_youtube_dl.py -q` (sandboxed) and `uv run pytest tests/test_web_settings.py -q` (`BypassSandbox: true` for Starlette `TestClient`), expecting `0 failed`.
- Run the full suite `uv run pytest -q` (`BypassSandbox: true`) on Windows and confirm all tests pass.
