# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0

"""Synchronize a browser's simulated clock with the test server's action requests."""


def action_finished(page, action, accepts=lambda params: True):
    return page.expect_request_finished(
        lambda request: (
            request.url.endswith("/api/action")
            and request.post_data_json["action"] == action
            and accepts(request.post_data_json["params"])
        ),
        timeout=5000,
    )
