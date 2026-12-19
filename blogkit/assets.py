import os
import shutil
import stat
from pathlib import Path


def _remove_readonly(function, path, error):
    os.chmod(path, stat.S_IWRITE)
    function(path)


def clean_dist(dist):
    if dist.exists():
        shutil.rmtree(dist, onexc=_remove_readonly)
    dist.mkdir(parents=True)


def copy_static(static_dir, dist):
    shutil.copytree(static_dir, dist, dirs_exist_ok=True, copy_function=shutil.copyfile)


def write_nojekyll(dist):
    (dist / ".nojekyll").write_text("", encoding="utf-8")
