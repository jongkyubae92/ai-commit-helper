"""실행: python -m unittest -v  (실제 AI API는 호출하지 않는다)"""

import contextlib
import io
import json
import os
import subprocess
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

import main

COMMIT_DRAFT = {"title": "feat: 인사 함수 추가", "body": ["app.py에 인사 함수를 추가"]}
PR_DRAFT = {"title": "feat: 인사 함수 추가", "why": ["이유"], "what": ["- 내용"], "how_to_test": ["실행"]}
# 저장소에 키처럼 보이는 문자열을 그대로 남기지 않으려고 나눠 적는다
FAKE_KEY = "AIza" + "x" * 35


def api_response(draft, finish="STOP"):
    body = {"candidates": [{"finishReason": finish, "content": {"parts": [{"text": json.dumps(draft)}]}}]}
    return io.BytesIO(json.dumps(body).encode())


def git(*args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args], check=True, capture_output=True)


class CliTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(temp.name)
        git("init", "-b", "main")
        Path("app.py").write_text("print('hi')\n", encoding="utf-8")
        git("add", ".")
        git("commit", "-m", "init")

    def run_cli(self, *argv, response=None, key="test-key"):
        """(종료 코드, 출력, 전송한 프롬프트)를 돌려준다."""
        out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        with mock.patch.dict(os.environ, {"AI_API_KEY": key}), contextlib.redirect_stdout(out), \
                mock.patch("urllib.request.urlopen", side_effect=[response]) as urlopen:
            code = main.main(list(argv))
        out.seek(0)
        self.urlopen = urlopen
        sent = json.loads(urlopen.call_args[0][0].data) if urlopen.called else None
        return code, out.read(), sent

    def edit(self, text="print('hello')\n"):
        Path("app.py").write_text(text, encoding="utf-8")

    def test_no_changes(self):
        for command in ("commit", "pr"):
            code, out, sent = self.run_cli(command, key="")
            self.assertEqual((code, sent), (0, None))
            self.assertIn("변경 사항이 없습니다", out)

    def test_missing_key(self):
        self.edit()
        code, out, _ = self.run_cli("commit", key="")
        self.assertEqual(code, 1)
        self.assertIn("AI_API_KEY 환경변수가 설정되지 않았습니다", out)

    def test_not_repo_root(self):
        os.mkdir("sub")
        os.chdir("sub")
        code, out, _ = self.run_cli("commit")
        os.chdir("..")
        self.assertEqual(code, 1)
        self.assertIn("루트", out)

    def test_commit(self):
        self.edit()
        code, out, sent = self.run_cli("commit", "-temperature", "0.9", "-max-tokens", "500", "-why", "인사 변경",
                                       response=api_response(COMMIT_DRAFT))
        self.assertEqual(code, 0)
        self.assertIn("--- Commit Message ---\nfeat: 인사 함수 추가\n\n- app.py", out)
        self.assertIn("호출 횟수: 1회", out)
        prompt = sent["contents"][0]["parts"][0]["text"]
        self.assertIn("+print('hello')", prompt)
        self.assertIn("인사 변경", prompt)
        self.assertEqual(sent["generationConfig"]["temperature"], 0.9)
        self.assertEqual(sent["generationConfig"]["maxOutputTokens"], 500)
        self.assertEqual(self.urlopen.call_count, 1)

    def test_commit_uses_only_staged_changes(self):
        self.edit("staged = 1\n")
        git("add", ".")
        self.edit("unstaged = 1\n")
        _, _, sent = self.run_cli("commit", response=api_response(COMMIT_DRAFT))
        prompt = sent["contents"][0]["parts"][0]["text"]
        self.assertIn("+staged", prompt)
        self.assertNotIn("+unstaged", prompt)

    def test_untracked_only(self):
        Path("새 파일.py").write_text("x = 1\n", encoding="utf-8")
        code, out, _ = self.run_cli("commit")
        self.assertEqual(code, 1)
        self.assertIn("새 파일.py", out)
        self.assertIn("git add", out)

    def test_first_commit(self):
        os.mkdir("new")
        os.chdir("new")
        git("init", "-b", "main")
        Path("a.py").write_text("first = 1\n", encoding="utf-8")
        git("add", ".")
        for command, draft in (("commit", COMMIT_DRAFT), ("pr", PR_DRAFT)):
            code, _, sent = self.run_cli(command, response=api_response(draft))
            self.assertEqual(code, 0)
            self.assertIn("+first", sent["contents"][0]["parts"][0]["text"])
        os.chdir("..")

    def test_pr_includes_committed_changes(self):
        git("switch", "-c", "feature/hello")
        self.edit()
        git("commit", "-am", "hello")
        code, out, sent = self.run_cli("pr", response=api_response(PR_DRAFT))
        self.assertEqual(code, 0)
        self.assertIn("현재 브랜치: feature/hello", out)
        self.assertIn("## Why\n- 이유\n\n## What\n- 내용\n\n## How to Test\n- 실행", out)
        self.assertIn("+print('hello')", sent["contents"][0]["parts"][0]["text"])

    def test_pr_unknown_base(self):
        code, out, _ = self.run_cli("pr", "-base", "nope")
        self.assertEqual(code, 1)
        self.assertIn("-base", out)

    def test_convention_replaces_default(self):
        self.edit()
        Path("rule.md").write_text("제목 앞에 이모지를 붙인다", encoding="utf-8")
        _, _, sent = self.run_cli("commit", "-convention", "rule.md", response=api_response(COMMIT_DRAFT))
        prompt = sent["contents"][0]["parts"][0]["text"]
        self.assertIn("이모지", prompt)
        self.assertNotIn("feat, fix", prompt)

    def test_safe_mode_on_and_off(self):
        self.edit(f'KEY = "{FAKE_KEY}"\n')
        _, out, sent = self.run_cli("commit", response=api_response(COMMIT_DRAFT))
        self.assertNotIn(FAKE_KEY, json.dumps(sent))
        self.assertIn("API 키 1건", out)
        _, _, sent = self.run_cli("commit", "--no-safe-mode", response=api_response(COMMIT_DRAFT))
        self.assertIn(FAKE_KEY, json.dumps(sent))

    def test_api_errors(self):
        self.edit()
        http = urllib.error.HTTPError("u", 429, "", {}, io.BytesIO(b'{"error": {"message": "quota"}}'))
        cases = [
            (http, ["HTTP 429", "quota"]),
            (urllib.error.URLError("no route"), ["연결하지 못했습니다", "no route"]),
            (TimeoutError("timed out"), ["timed out"]),
            (api_response(COMMIT_DRAFT, "MAX_TOKENS"), ["-max-tokens"]),
            (api_response(COMMIT_DRAFT, "SAFETY"), ["SAFETY"]),
            (io.BytesIO(b"<html>"), ["JSON"]),
            (io.BytesIO(b'{"promptFeedback": {"blockReason": "OTHER"}}'), ["OTHER"]),
        ]
        for response, expected in cases:
            with self.subTest(expected=expected):
                code, out, _ = self.run_cli("commit", response=response)
                self.assertEqual(code, 1)
                for text in expected:
                    self.assertIn(text, out)

    def test_invalid_options(self):
        for argv in (["-temperature", "3"], ["-max-tokens", "0"]):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                main.parse_args(["commit", *argv])


class SafeModeTest(unittest.TestCase):
    def setUp(self):
        silence = contextlib.redirect_stdout(io.StringIO())
        silence.__enter__()
        self.addCleanup(silence.__exit__, None, None, None)

    def test_mask(self):
        secrets = {
            f'+k = "{FAKE_KEY}"': FAKE_KEY,
            '+password = "hunter22"': "hunter22",
            '+  "api_key": "abcd1234"': "abcd1234",
            "+DB_PASSWORD=hunter22": "hunter22",
            "+  password: hunter22": "hunter22",
            "+url = postgres://bob:hunter22@db/x": "hunter22",
            "+mail = bob@example.com": "bob@example.com",
            "+tel 010-1234-5678": "010-1234-5678",
            "+-----BEGIN RSA PRIVATE KEY-----\n+abc\n+-----END RSA PRIVATE KEY-----": "abc",
        }
        for text, secret in secrets.items():
            with self.subTest(text=text):
                self.assertNotIn(secret, main.mask(text)[0])

    def test_mask_keeps_code(self):
        code = "+max_tokens = args.max_tokens\n+password = read_password()\n+for key in keys:"
        self.assertEqual(main.mask(code), (code, {}))

    def test_sensitive_files_and_limits(self):
        diff = "".join(f"diff --git a/{n} b/{n}\n+{n}-content\n" for n in ("config/.env", "my.pem", "a.py", "b.py", "c.py"))
        result = main.apply_safe_mode(diff, 2, 100)
        for name, included in (("config/.env", False), ("my.pem", False), ("a.py", True), ("b.py", True), ("c.py", False)):
            self.assertEqual(f"{name}-content" in result, included, name)
        self.assertEqual(main.apply_safe_mode(diff, 10, 1).split("\n")[0], "diff --git a/a.py b/a.py")
        self.assertNotIn("a.py-content", main.apply_safe_mode(diff, 10, 1))
        self.assertNotIn("생략", main.apply_safe_mode("diff --git a/a b/a\n+1", 1, 2))


class PolishTest(unittest.TestCase):
    def test_title_limits(self):
        with contextlib.redirect_stdout(io.StringIO()):
            for command, draft, limit in (("commit", COMMIT_DRAFT, 72), ("pr", PR_DRAFT, 80)):
                for title in ("feat: " + "단어 " * 40, "가" * 200):
                    result, _ = main.polish(command, {**draft, "title": title})
                    self.assertLessEqual(len(result), limit)
                    self.assertTrue(result.endswith("…"))
        self.assertEqual(main.polish("commit", {**COMMIT_DRAFT, "title": "a\nb."})[0], "a b")

    def test_empty_section_is_rejected(self):
        for draft in ({**PR_DRAFT, "why": [" "]}, {**PR_DRAFT, "what": None}, {**PR_DRAFT, "title": ""}, []):
            with self.assertRaises(main.AppError):
                main.polish("pr", draft)


if __name__ == "__main__":
    unittest.main()
