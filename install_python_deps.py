# Copyright 2019-present PlatformIO <contact@platformio.org>
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.


import sys
import subprocess
import os
from tempfile import mkdtemp

from os import makedirs, remove, walk
from os.path import abspath, dirname, isdir, isfile, join, normpath
from shutil import rmtree

pio_tools = dirname(abspath(__file__))
python_exe = normpath(sys.executable)
# Bump this name in both scripts when changing the bundled dependencies.
COMPAT_PACKAGE_DIR = "py3_compat_v2"
COMPAT_PACKAGE_MARKER = ".complete"


def build_packages():
    packages = [
        "intelhex==2.3.0",
        "jinja2==3.1.2",
        "beautifulsoup4==4.11.1",
        "fuzzywuzzy==0.17.0",
        "prettytable==3.3.0",
        "jsonschema==4.14.0",
        "six==1.16.0"
    ]
    if sys.version_info < (3, 9):
        packages.extend(["future==0.18.1", "pyelftools>=0.30"])
    else:
        packages.extend([
            "attrs==26.1.0",
            "looseversion==1.3.0",
            "markupsafe==3.0.4",
            "pyelftools==0.32",
            "pyrsistent==0.20.0",
            # Newer soupsieve releases can require Python 3.11 regex syntax.
            "soupsieve==2.5",
            "wcwidth==0.9.5",
        ])

    packages_dir = join(pio_tools, "package_deps")
    if not isdir(packages_dir):
        try:
            makedirs(packages_dir)
        except OSError:
            if not isdir(packages_dir):
                raise

    if sys.version_info < (3, 9):
        target_dir = join(packages_dir, "py%d_old" % sys.version_info.major)
        if isdir(target_dir):
            rmtree(target_dir)
        makedirs(target_dir)
        install_packages(target_dir, packages)
        return

    target_dir = join(packages_dir, COMPAT_PACKAGE_DIR)
    marker = join(target_dir, COMPAT_PACKAGE_MARKER)
    if isdir(target_dir):
        if not isfile(marker):
            raise RuntimeError("Incomplete Python dependency bundle: %s" % target_dir)
        return

    staging_dir = mkdtemp(prefix=".py3-compat-", dir=packages_dir)
    try:
        install_packages(staging_dir, packages)
        with open(join(staging_dir, COMPAT_PACKAGE_MARKER), "w"):
            pass
        try:
            os.rename(staging_dir, target_dir)
        except OSError:
            if not isfile(marker):
                raise
    finally:
        if isdir(staging_dir):
            rmtree(staging_dir)


def install_packages(target_dir, packages):
    subprocess.check_call([
        python_exe, "-m", "pip", "install", "--no-cache-dir",
        "--no-compile", "-t", target_dir
    ] + packages)
    cleanup_packages(target_dir)


def cleanup_packages(package_dir):
    for root, dirs, files in walk(package_dir):
        for t in ("_test", "test", "tests"):
            if t in dirs:
                rmtree(join(root, t))
        for name in files:
            if name.endswith((".chm", ".pyc")):
                remove(join(root, name))

if __name__ == "__main__":
    build_packages()
