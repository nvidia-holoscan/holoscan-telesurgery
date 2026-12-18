# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0

"""Configuration writes preserve credentials and private file permissions."""

import os
import stat

import pytest
from telesurgery_core.configuration import load, save


def test_private_yaml_and_atomic_replacement(tmp_path):
    path = tmp_path / "nodes.yaml"
    settings = {"room": {"token": "private", "port": 7448, "enabled": False}}
    assert load(path) == {}
    save(path, settings)
    assert load(path) == settings
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert "enabled: false" in path.read_text()
    save(path, {})
    assert load(path) == {}
    assert stat.S_IMODE(path.stat().st_mode) == 0o600


def test_permissive_umask_keeps_files_and_new_directories_private(tmp_path):
    shared = tmp_path / "shared"
    shared.mkdir()
    shared.chmod(0o755)
    previous = os.umask(0)
    try:
        save(shared / "peers.yaml", {"host:7447": "pin"})
        save(tmp_path / "state" / "node" / "surgeons.yaml", {"token": "private"})
    finally:
        os.umask(previous)
    # The file is private even where the operator made its directory readable.
    assert stat.S_IMODE((shared / "peers.yaml").stat().st_mode) == 0o600
    assert stat.S_IMODE(shared.stat().st_mode) == 0o755
    created = tmp_path / "state" / "node"
    assert stat.S_IMODE(created.stat().st_mode) == 0o700
    assert stat.S_IMODE((created / "surgeons.yaml").stat().st_mode) == 0o600


def test_invalid_configuration_never_overwrites_the_original(tmp_path):
    path = tmp_path / "nodes.yaml"
    path.write_text("[]")
    with pytest.raises(ValueError, match="mapping"):
        load(path)
    assert path.read_text() == "[]"
    path.write_text("token: [unterminated")
    with pytest.raises(ValueError, match="Invalid YAML"):
        load(path)
