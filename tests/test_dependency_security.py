"""Transitive TLS root-store and W3C TraceContext security regressions, without a database."""

import asyncio
import importlib.metadata
import importlib.util
import ssl
import time

import pytest

VALID_TRACEPARENT = "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01"
COMPROMISED_EMSIGN_ROOTS = frozenset({
    "emSign ECC Root CA - G3",
    "emSign Root CA - C1",
    "emSign ECC Root CA - C3",
})


def _version_tuple(raw: str) -> tuple[int, ...]:
    parts: list[int] = []
    for token in raw.split("."):
        digits = "".join(ch for ch in token if ch.isdigit())
        if not digits:
            break
        parts.append(int(digits))
    return tuple(parts)


def test_certifi_bundle_removes_compromised_emsign_roots_and_keeps_g1():
    certifi = pytest.importorskip("certifi")
    context = ssl.create_default_context(cafile=certifi.where())
    common_names = {
        value
        for cert in context.get_ca_certs()
        for rdn in cert.get("subject", ())
        for key, value in rdn
        if key == "commonName"
    }
    assert common_names.isdisjoint(COMPROMISED_EMSIGN_ROOTS)
    assert "emSign Root CA - G1" in common_names


def test_opentelemetry_traceparent_rejects_oversized_and_embedded_newline_headers():
    trace = pytest.importorskip("opentelemetry.trace")
    tracecontext = pytest.importorskip("opentelemetry.trace.propagation.tracecontext")
    propagator = tracecontext.TraceContextTextMapPropagator()

    valid = trace.get_current_span(propagator.extract({"traceparent": VALID_TRACEPARENT}))
    assert valid.get_span_context().is_valid

    oversized = f"{VALID_TRACEPARENT}-{'a' * 500}"
    assert len(oversized) > 512
    rejected_oversized = trace.get_current_span(propagator.extract({"traceparent": oversized}))
    assert not rejected_oversized.get_span_context().is_valid

    for suffix in (f"-{' ' * 400}\nx", f"{' ' * 25000}\nx"):
        started = time.perf_counter()
        extracted = propagator.extract({"traceparent": VALID_TRACEPARENT + suffix})
        elapsed = time.perf_counter() - started
        assert not trace.get_current_span(extracted).get_span_context().is_valid
        assert elapsed < 0.25


def test_opentelemetry_tracestate_discards_oversized_headers_and_preserves_full_table():
    trace = pytest.importorskip("opentelemetry.trace")
    span_module = pytest.importorskip("opentelemetry.trace.span")
    tracecontext = pytest.importorskip("opentelemetry.trace.propagation.tracecontext")
    propagator = tracecontext.TraceContextTextMapPropagator()

    oversized_state = "vendor=ok" + ("," * 8200)
    extracted = propagator.extract({
        "traceparent": VALID_TRACEPARENT,
        "tracestate": oversized_state,
    })
    span_context = trace.get_current_span(extracted).get_span_context()
    assert span_context.is_valid
    assert len(span_context.trace_state) == 0

    full = span_module.TraceState([(f"k{index}", "v") for index in range(32)])
    assert len(full) == 32
    unchanged = full.update("k32", "v")
    assert len(unchanged) == 32 and "k32" not in unchanged
    updated = full.update("k0", "next")
    assert len(updated) == 32 and updated["k0"] == "next"


def test_mcp_server_handles_hostile_trace_metadata_without_crashing():
    mcp = pytest.importorskip("mcp")
    from mcp import types

    from pg_agmemory.mcp_adapter import AdapterSettings, NativeClient, create_server

    async def exercise():
        settings = AdapterSettings("http://127.0.0.1:1", "fixed.identity.signature")
        async with settings.client() as http:
            server = create_server(NativeClient(http))
            async with mcp.Client(server) as client:
                meta: types.RequestParamsMeta = {
                    "traceparent": f"{VALID_TRACEPARENT}-{' ' * 25000}\nx",
                    "tracestate": "vendor=ok" + ("," * 9000),
                }
                listed = await client.list_tools(meta=meta, cache_mode="bypass")
                assert [tool.name for tool in listed.tools] == [
                    "memory_recall",
                    "memory_remember",
                    "memory_explain",
                    "memory_forget",
                ]
                oversized_tracestate_meta: types.RequestParamsMeta = {
                    "traceparent": VALID_TRACEPARENT,
                    "tracestate": "vendor=ok" + ("," * 9000),
                }
                called = await client.call_tool(
                    "memory_recall",
                    {},
                    meta=oversized_tracestate_meta,
                )
                assert called.is_error is True
                assert called.structured_content is not None
                assert called.structured_content["error"]["code"] == "invalid_request"

    asyncio.run(exercise())


def test_langgraph_extra_uses_patched_sdk_without_orjson():
    pytest.importorskip("langgraph")
    pytest.importorskip("langgraph_sdk")
    assert _version_tuple(importlib.metadata.version("langgraph")) >= (1, 2, 14)
    assert _version_tuple(importlib.metadata.version("langgraph-sdk")) >= (0, 4, 6)
    assert _version_tuple(importlib.metadata.version("langsmith")) >= (0, 16, 12)
    assert importlib.util.find_spec("orjson") is None
    assert importlib.util.find_spec("meteorjson") is not None


def test_development_eval_extra_uses_patched_transitive_dependencies():
    pytest.importorskip("minisweagent")
    assert _version_tuple(importlib.metadata.version("litellm")) >= (1, 102, 2)
    assert _version_tuple(importlib.metadata.version("aiohttp")) >= (3, 14, 4)
    assert _version_tuple(importlib.metadata.version("filelock")) >= (4, 3, 0)
