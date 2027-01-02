"""Spec 008: token health and refresh for every channel. Offline: HTTP and gh are mocked."""
import io
import json
import os
import unittest
from contextlib import redirect_stdout
from unittest import mock

from factory import tokens
from factory.tokens import ROOT

GOOD = json.dumps({"client_id": "cid", "client_secret": "SECRET-A", "refresh_token": "SECRET-B"})
CH = {"id": "ai_tomorrow", "name": "AI Tomorrow", "secret_prefix": "AI_TOMORROW", "platforms": ["youtube", "instagram"]}


def http(*replies):
    return mock.patch.object(tokens, "_http_json", side_effect=list(replies))


class TokenTests(unittest.TestCase):
    def test_ac1_youtube_statuses(self):
        cases = [
            ((200, {"access_token": "x", "scope": "https://www.googleapis.com/auth/youtube.upload"}), tokens.OK),
            ((200, {"access_token": "x", "refresh_token_expires_in": 3 * 86400}), tokens.EXPIRING),
            ((400, {"error": "invalid_grant"}), tokens.EXPIRED),
            ((401, {"error": "invalid_client"}), tokens.INVALID),
            ((0, {}), tokens.UNKNOWN),
        ]
        for reply, want in cases:
            with self.subTest(want), http(reply):
                self.assertEqual(tokens.check_youtube(GOOD)[0], want)
        self.assertEqual(tokens.check_youtube("")[0], tokens.MISSING)
        for bad in ("{}", "nope", "[]"):
            self.assertEqual(tokens.check_youtube(bad)[0], tokens.INVALID)

    def test_ac2_instagram_statuses(self):
        self.assertEqual(tokens.check_instagram("", "")[0], tokens.MISSING)
        self.assertEqual(tokens.check_instagram("IGx", "")[0], tokens.MISSING)
        with http((200, {"username": "a"})) as h:
            self.assertEqual(tokens.check_instagram("IGx", "1")[0], tokens.OK)
            self.assertTrue(h.call_args[0][0].startswith("https://graph.instagram.com/"))
        with http((400, {"error": {"code": 190}})):
            self.assertEqual(tokens.check_instagram("IGx", "1")[0], tokens.EXPIRED)
        with http((400, {"error": {"code": 100}})):
            self.assertEqual(tokens.check_instagram("EAx", "1")[0], tokens.INVALID)
        for expires_at, want in ((0, tokens.OK), (5 * 86400, tokens.EXPIRING), (50 * 86400, tokens.OK)):
            with http((200, {}), (200, {"data": {"expires_at": expires_at}})) as h:
                self.assertEqual(tokens.check_instagram("EAx", "1", now=0.0001)[0], want)
                self.assertTrue(h.call_args_list[0][0][0].startswith("https://graph.facebook.com/"))

    def _main(self, env, *replies):
        out = io.StringIO()
        env = {"GITHUB_STEP_SUMMARY": "", **env}
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(tokens, "load_channels", return_value=[CH]), \
                http(*replies), redirect_stdout(out):
            return tokens.main(["check"]), out.getvalue()

    def test_ac3_red_only_for_broken_tokens_and_no_values_printed(self):
        self.assertEqual(self._main({})[0], 0)
        code, out = self._main({"AI_TOMORROW_YOUTUBE_TOKEN_JSON": GOOD}, (400, {"error": "invalid_grant"}))
        self.assertEqual(code, 1)
        self.assertIn("| AI Tomorrow | YouTube | expired |", out)
        self.assertNotIn("SECRET", out)

    def _refresh(self, env, reply=None, rc=0):
        out = io.StringIO()
        with mock.patch.dict(os.environ, env, clear=True), http(*([reply] if reply else [])), redirect_stdout(out), \
                mock.patch.object(tokens.subprocess, "run", return_value=mock.Mock(returncode=rc)) as run:
            return tokens.refresh_all_instagram([CH]), out.getvalue(), run

    def test_ac4_instagram_renewal_is_saved_over_stdin(self):
        env = {"AI_TOMORROW_IG_ACCESS_TOKEN": "IGold", "SECRETS_ADMIN_TOKEN": "adm", "GITHUB_REPOSITORY": "o/r"}
        new = (200, {"access_token": "IGnew", "expires_in": 60 * 86400})
        failed, out, run = self._refresh(env, new)
        self.assertEqual(failed, 0)
        self.assertEqual(run.call_args.args[0][:4], ["gh", "secret", "set", "AI_TOMORROW_IG_ACCESS_TOKEN"])
        self.assertNotIn("IGnew", run.call_args.args[0])
        self.assertEqual(run.call_args.kwargs["input"], "IGnew")
        self.assertNotIn("IGnew", out + str(self._refresh(env, new, rc=1)[1]))
        self.assertEqual(self._refresh(env, new, rc=1)[0], 1)
        self.assertEqual(self._refresh(env, (400, {}))[0], 1)

    def test_ac4_no_renewal_without_a_way_to_save(self):
        failed, out, run = self._refresh({"AI_TOMORROW_IG_ACCESS_TOKEN": "IGold"})
        self.assertEqual(failed, 1)
        self.assertIn("SECRETS_ADMIN_TOKEN", out)
        run.assert_not_called()
        self.assertEqual(self._refresh({"AI_TOMORROW_IG_ACCESS_TOKEN": "EAold"})[0], 0)

    def test_ac5_every_channel_is_wired_in_the_workflows(self):
        wf = {n: (ROOT / ".github/workflows" / n).read_text(encoding="utf-8")
              for n in ("token-health.yml", "daily-factory.yml", "upload.yml")}
        for ch in tokens.load_channels():
            self.assertEqual(ch["secret_prefix"], ch["id"].upper())  # upload.py derives the name from the id
            yt = "{0}: ${{{{ secrets.{0} }}}}".format(tokens.youtube_secret(ch))
            for name, text in wf.items():
                self.assertIn(" " + yt, text, f"{ch['id']} in {name}")
            self.assertIn(f"- {ch['id']}\n", wf["upload.yml"])
            for secret in tokens.instagram_secrets(ch):
                self.assertIn("{0}: ${{{{ secrets.{0} }}}}".format(secret), wf["token-health.yml"])


if __name__ == "__main__":
    unittest.main()
