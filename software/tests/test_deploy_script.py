"""deploy.sh must refuse to leave failing code on the Pi (V1 O1). Runs the real script against a throwaway git pair."""
import os
import shutil
import subprocess
import textwrap
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "deploy" / "deploy.sh"
pytestmark = pytest.mark.skipif(shutil.which("git") is None or shutil.which("bash") is None, reason="needs git and bash")


def sh(cmd, cwd, check=True):
    return subprocess.run(cmd, cwd=cwd, shell=True, check=check, capture_output=True, text=True,
                          env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                               "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})


@pytest.fixture
def rig(tmp_path):
    origin, pi = tmp_path / "origin.git", tmp_path / "pi"
    sh(f"git init -q --bare {origin}", tmp_path)
    work = tmp_path / "work"
    sh(f"git clone -q {origin} {work}", tmp_path)
    (work / "software" / "deploy").mkdir(parents=True)
    shutil.copy(SCRIPT, work / "software" / "deploy" / "deploy.sh")
    (work / "software" / "deploy" / "install-units.sh").write_text("#!/usr/bin/env bash\ntouch \"$(dirname \"$0\")/../restarted\"\n")
    (work / "software" / "result.txt").write_text("pass\n")
    sh("chmod +x software/deploy/*.sh && git add -A && git commit -q -m one && git push -q origin HEAD", work)
    sh(f"git clone -q {origin} {pi}", tmp_path)
    soft = pi / "software"
    (soft / ".venv" / "bin").mkdir(parents=True)                      # shims instead of a real venv
    (soft / ".venv" / "bin" / "pip").write_text("#!/usr/bin/env bash\nexit 0\n")
    (soft / ".venv" / "bin" / "python").write_text(textwrap.dedent("""\
        #!/usr/bin/env bash
        # stands in for `python -m pytest -q`: passes when result.txt says pass
        grep -q pass result.txt
        """))
    sh("chmod +x .venv/bin/*", soft)
    (pi / ".gitignore").write_text("")
    return work, soft


def push_change(work, text):
    (work / "software" / "result.txt").write_text(text + "\n")
    sh("git add -A && git commit -q -m change && git push -q origin HEAD", work)


def deploy(soft):
    return sh("deploy/deploy.sh", soft, check=False)


def test_passing_tests_deploy_and_restart(rig):
    work, soft = rig
    push_change(work, "pass again")
    r = deploy(soft)
    assert r.returncode == 0 and "deployed" in r.stdout and (soft / "restarted").exists()
    assert (soft / "result.txt").read_text() == "pass again\n"


def test_failing_tests_roll_back_and_do_not_restart(rig):
    work, soft = rig
    before = sh("git rev-parse HEAD", soft).stdout
    push_change(work, "broken")
    r = deploy(soft)
    assert r.returncode == 1 and "tests failed" in r.stderr
    assert not (soft / "restarted").exists()
    assert sh("git rev-parse HEAD", soft).stdout == before and (soft / "result.txt").read_text() == "pass\n"


def test_local_changes_are_refused_before_anything_is_pulled(rig):
    work, soft = rig
    (soft / "result.txt").write_text("edited by hand\n")
    push_change(work, "pass newer")
    r = deploy(soft)
    assert r.returncode == 1 and "local changes" in r.stderr and not (soft / "restarted").exists()
