"""Composite analysis tools that aggregate multiple data sources."""

from __future__ import annotations

import fnmatch
import hashlib
import re
from collections import defaultdict
from typing import Annotated, Any, TypedDict

import ida_funcs
import ida_nalt
import ida_search
import ida_segment
import idaapi
import idautils
import idc

from . import compat
from .api_core import _get_strings_cache
from .rpc import tool, unsafe
from .sync import idasync, tool_timeout, IDAError
from .utils import (
    parse_address,
    get_function,
    get_prototype,
    get_callees,
    get_callers,
    get_all_xrefs,
    get_all_comments,
    extract_function_strings,
    extract_function_constants,
    get_stack_frame_variables_internal,
    decompile_function_safe,
    get_assembly_lines,
    normalize_list_input,
)

# Max decompile lines before truncation.
_DECOMPILE_LINE_CAP = 100
# Max strings/constants returned in compact mode.
_TOP_STRINGS = 10
_TOP_CONSTANTS = 10
# Constants filtered out of extract_function_constants results.
_BORING_CONSTANTS = frozenset({0, 1, -1, 0xFF, 0xFFFF, 0xFFFFFFFF, 0xFFFFFFFFFFFFFFFF})


class BasicBlockSummary(TypedDict):
    count: int
    cyclomatic_complexity: int


class AnalyzeFunctionResult(TypedDict, total=False):
    addr: str
    name: str
    prototype: str | None
    size: int
    decompiled: str | None
    decompile_error: str | None
    decompile_truncated: int
    assembly: str | None
    strings: list[str]
    constants: list[dict[str, Any]]
    callees: list[str]
    callers: list[str]
    xrefs: dict[str, Any]
    comments: dict[str, Any]
    basic_blocks: BasicBlockSummary
    error: str | None


class ComponentFunctionSummary(TypedDict, total=False):
    addr: str
    name: str
    prototype: str | None
    size: int
    callees: list[str]
    strings: list[str]
    basic_blocks: int
    complexity: int
    error: str


ComponentGraphEdge = TypedDict(
    "ComponentGraphEdge",
    {"from": str, "to": str, "name": str},
)


class InternalCallGraph(TypedDict):
    nodes: list[str]
    edges: list[ComponentGraphEdge]


class SharedGlobalInfo(TypedDict):
    addr: str
    name: str
    accessed_by: list[str]


class AnalyzeComponentResult(TypedDict, total=False):
    functions: list[ComponentFunctionSummary]
    internal_call_graph: InternalCallGraph
    shared_globals: list[SharedGlobalInfo]
    interface_functions: list[str]
    internal_only: list[str]
    string_usage: dict[str, list[str]]
    error: str


class DiffBeforeAfterResult(TypedDict, total=False):
    before: str | None
    after: str | None
    action_applied: str
    changes_detected: bool
    error: str


class TraceDataFlowNode(TypedDict):
    addr: str
    func: str | None
    instruction: str | None
    type: str
    name: str | None
    depth: int


TraceDataFlowEdge = TypedDict(
    "TraceDataFlowEdge",
    {"from": str, "to": str, "type": str},
)


class TraceDataFlowResult(TypedDict, total=False):
    start: str
    direction: str
    depth_reached: int
    nodes: list[TraceDataFlowNode]
    edges: list[TraceDataFlowEdge]
    error: str


# ---------------------------------------------------------------------------
# Internal helpers (no @tool — called from within @idasync context)
# ---------------------------------------------------------------------------

def _resolve_addr(addr: str) -> int:
    """Resolve address or name to ea. Raises IDAError on failure."""
    import idaapi

    try:
        return parse_address(addr)
    except IDAError:
        ea = idaapi.get_name_ea(idaapi.BADADDR, addr)
        if ea == idaapi.BADADDR:
            raise IDAError(f"Address/name not found: {addr!r}")
        return ea


def _basic_block_info(ea: int) -> BasicBlockSummary:
    """Return block count and cyclomatic complexity for the function at *ea*."""
    import idaapi

    func = idaapi.get_func(ea)
    if func is None:
        return {"count": 0, "cyclomatic_complexity": 0}

    fc = idaapi.FlowChart(func)
    nodes = 0
    edges = 0
    for block in fc:
        nodes += 1
        for _ in block.succs():
            edges += 1

    return {"count": nodes, "cyclomatic_complexity": edges - nodes + 2}


def _filter_constants(raw: list[dict], limit: int = _TOP_CONSTANTS) -> list[dict]:
    """Drop boring constants, return top N by absolute value."""
    out = []
    for c in raw:
        val = c.get("value", 0)
        if not isinstance(val, int):
            continue
        if abs(val) < 0x100 or val in _BORING_CONSTANTS:
            continue
        out.append(c)
    out.sort(key=lambda c: abs(c.get("value", 0)) if isinstance(c.get("value"), int) else 0, reverse=True)
    return out[:limit]


def _cap_decompile(code: str | None) -> tuple[str | None, int | None]:
    """Cap decompiled output at _DECOMPILE_LINE_CAP lines.
    Returns (possibly_truncated_code, total_lines_or_None)."""
    if code is None:
        return None, None
    lines = code.split("\n")
    total = len(lines)
    if total <= _DECOMPILE_LINE_CAP:
        return code, None  # not truncated
    truncated = "\n".join(lines[:_DECOMPILE_LINE_CAP])
    return truncated, total


def _compact_strings(raw: list[dict], limit: int = _TOP_STRINGS) -> list[str]:
    """Return just the string values, deduplicated, capped at limit."""
    seen: set[str] = set()
    out: list[str] = []
    for s in raw:
        val = s.get("value") or s.get("string", "")
        if val and val not in seen:
            seen.add(val)
            out.append(val)
            if len(out) >= limit:
                break
    return out


def _compact_callees(raw: list[dict]) -> list[str]:
    """Return just callee names/addresses as strings."""
    return [c.get("name") or c.get("addr", "?") for c in raw]


def _analyze_function_internal(
    ea: int, *, include_asm: bool = False
) -> AnalyzeFunctionResult:
    """Core analysis logic — must be called from an @idasync context.

    Returns a compact response by default: decompilation capped at 100 lines,
    top 10 strings as values only, top 10 non-trivial constants, no disassembly.
    Pass include_asm=True to include full disassembly."""
    import idaapi

    result: dict = {"addr": hex(ea), "error": None}

    try:
        func = idaapi.get_func(ea)
        if func is None:
            result["error"] = f"No function at {hex(ea)}"
            return result

        result["name"] = idaapi.get_func_name(ea) or ""
        result["prototype"] = get_prototype(func)
        result["size"] = func.end_ea - func.start_ea

        # Decompilation — capped at _DECOMPILE_LINE_CAP lines.
        raw_code, decompile_err = decompile_function_safe(ea)
        if raw_code is None:
            result["decompiled"] = None
            if decompile_err:
                result["decompile_error"] = decompile_err
        else:
            code, total_lines = _cap_decompile(raw_code)
            result["decompiled"] = code
            if total_lines is not None:
                result["decompile_truncated"] = total_lines

        # Assembly — opt-in only.
        if include_asm:
            try:
                result["assembly"] = get_assembly_lines(ea)
            except Exception:
                result["assembly"] = None

        # Strings — top 10 values only.
        result["strings"] = _compact_strings(extract_function_strings(ea))
        # Constants — top 10 non-trivial.
        result["constants"] = _filter_constants(extract_function_constants(ea))
        # Callees/callers — names only.
        result["callees"] = _compact_callees(get_callees(hex(ea)))
        result["callers"] = _compact_callees(get_callers(hex(ea)))
        result["xrefs"] = get_all_xrefs(ea)
        result["comments"] = get_all_comments(ea)
        result["basic_blocks"] = _basic_block_info(ea)

    except Exception as exc:
        result["error"] = str(exc)

    return result


# ---------------------------------------------------------------------------
# Tool 1 — analyze_function
# ---------------------------------------------------------------------------


@tool
@idasync
@tool_timeout(120.0)
def analyze_function(
    addr: Annotated[str, "Function address or name"],
    include_asm: Annotated[bool, "Include full disassembly (default: false, saves tokens)"] = False,
) -> AnalyzeFunctionResult:
    """Compact single-function analysis: pseudocode, strings, constants, callers, callees, xrefs, blocks."""

    try:
        ea = _resolve_addr(addr)
    except IDAError as exc:
        return {"addr": addr, "error": str(exc)}

    return _analyze_function_internal(ea, include_asm=include_asm)


# ---------------------------------------------------------------------------
# Tool 2 — analyze_component
# ---------------------------------------------------------------------------


@tool
@idasync
@tool_timeout(180.0)
def analyze_component(
    addrs: Annotated[list[str] | str, "Function addresses (comma-separated or list)"],
) -> AnalyzeComponentResult:
    """Analyze related functions as a group: per-function summaries, internal call graph, shared data."""

    import idaapi
    import idautils

    raw = normalize_list_input(addrs)
    if not raw:
        return {"error": "Empty address list"}

    ea_map: dict[int, str] = {}
    for a in raw:
        try:
            ea_map[_resolve_addr(a)] = a
        except IDAError:
            return {"error": f"Cannot resolve address: {a!r}"}

    ea_set = set(ea_map.keys())

    # --- Per-function COMPACT summary (no decompile, no disasm) ---
    functions: list[dict] = []
    for ea in ea_set:
        func = idaapi.get_func(ea)
        if func is None:
            functions.append({"addr": hex(ea), "error": "No function"})
            continue
        name = idaapi.get_func_name(ea) or ""
        strings_raw = extract_function_strings(ea)
        top_strings = _compact_strings(strings_raw, limit=5)
        callee_list = _compact_callees(get_callees(hex(ea)))
        bb = _basic_block_info(ea)
        functions.append({
            "addr": hex(ea),
            "name": name,
            "prototype": get_prototype(func),
            "size": func.end_ea - func.start_ea,
            "callees": callee_list,
            "strings": top_strings,
            "basic_blocks": bb["count"],
            "complexity": bb["cyclomatic_complexity"],
        })

    # --- Internal call graph ---
    nodes = [hex(ea) for ea in ea_set]
    edges: list[dict] = []
    for ea in ea_set:
        for callee in (get_callees(hex(ea)) or []):
            callee_ea = callee.get("addr")
            if isinstance(callee_ea, str):
                try:
                    callee_ea = int(callee_ea, 16)
                except (ValueError, TypeError):
                    continue
            if callee_ea in ea_set:
                edges.append({
                    "from": hex(ea),
                    "to": hex(callee_ea),
                    "name": callee.get("name", ""),
                })

    # --- Shared globals ---
    func_globals: dict[int, set[int]] = {}
    for ea in ea_set:
        globals_accessed: set[int] = set()
        func = idaapi.get_func(ea)
        if func is None:
            func_globals[ea] = globals_accessed
            continue
        for head in idautils.Heads(func.start_ea, func.end_ea):
            for xref in idautils.XrefsFrom(head, 0):
                if xref.iscode:
                    continue
                ref_func = idaapi.get_func(xref.to)
                if ref_func is None and idaapi.is_loaded(xref.to):
                    globals_accessed.add(xref.to)
        func_globals[ea] = globals_accessed

    global_refcount: dict[int, list[str]] = defaultdict(list)
    for ea, gset in func_globals.items():
        fname = idaapi.get_func_name(ea) or hex(ea)
        for g in gset:
            global_refcount[g].append(fname)

    shared_globals = []
    for g_ea, accessors in sorted(global_refcount.items()):
        if len(accessors) >= 2:
            shared_globals.append({
                "addr": hex(g_ea),
                "name": idaapi.get_name(g_ea) or hex(g_ea),
                "accessed_by": sorted(accessors),
            })

    # --- Interface vs internal ---
    interface_functions: list[str] = []
    internal_only: list[str] = []
    for ea in ea_set:
        callers = get_callers(hex(ea))
        has_external = False
        for c in (callers or []):
            caller_addr = c.get("addr") or c.get("start_ea")
            if isinstance(caller_addr, str):
                try:
                    caller_addr = int(caller_addr, 16)
                except (ValueError, TypeError):
                    has_external = True
                    break
            if caller_addr not in ea_set:
                has_external = True
                break
        if has_external:
            interface_functions.append(hex(ea))
        else:
            internal_only.append(hex(ea))

    # --- String usage across functions ---
    string_funcs: dict[str, set[str]] = defaultdict(set)
    for ea in ea_set:
        fname = idaapi.get_func_name(ea) or hex(ea)
        for s in (extract_function_strings(ea) or []):
            sval = s.get("value") or s.get("string", "")
            if sval:
                string_funcs[sval].add(fname)

    string_usage = {
        s: sorted(fnames)
        for s, fnames in sorted(string_funcs.items())
        if len(fnames) >= 2
    }

    return {
        "functions": functions,
        "internal_call_graph": {"nodes": nodes, "edges": edges},
        "shared_globals": shared_globals,
        "interface_functions": interface_functions,
        "internal_only": internal_only,
        "string_usage": string_usage,
    }


# ---------------------------------------------------------------------------
# Tool 3 — diff_before_after
# ---------------------------------------------------------------------------

_VALID_ACTIONS = frozenset({"rename_func", "set_type", "set_comment"})



@tool
@unsafe
@idasync
@tool_timeout(120.0)
def diff_before_after(
    addr: Annotated[str, "Function address"],
    action: Annotated[str, "Action: 'rename_func', 'set_type', 'set_comment'"],
    action_args: Annotated[dict, "Arguments for the action"],
) -> DiffBeforeAfterResult:
    """Rename a function, set its type, or add a comment, and immediately see the
    before/after decompilation side by side. Use this instead of calling rename
    then decompile separately when you want to verify that a rename or type change
    actually improved readability. Actions: 'rename_func' (action_args: {name: str}),
    'set_type' (action_args: {type: str}), 'set_comment' (action_args: {comment: str}).
    Returns {before, after, action_applied, changes_detected}. Especially useful
    during batch renaming to confirm each change had the intended effect."""

    import idaapi
    import ida_hexrays
    import ida_typeinf

    if action not in _VALID_ACTIONS:
        return {"error": f"Invalid action {action!r}. Must be one of: {', '.join(sorted(_VALID_ACTIONS))}"}

    try:
        ea = _resolve_addr(addr)
    except IDAError as exc:
        return {"error": str(exc)}

    func = idaapi.get_func(ea)
    if func is None:
        return {"error": f"No function at {hex(ea)}"}

    # --- Before ---
    before, _ = decompile_function_safe(ea)

    # --- Apply action ---
    applied: str
    try:
        if action == "rename_func":
            name = action_args.get("name")
            if not name:
                return {"error": "action_args must contain 'name'"}
            from .api_modify import rename_at_ea

            ok, err = rename_at_ea(ea, name)
            if not ok:
                return {"error": err or f"set_name failed for {name!r}"}
            applied = f"Renamed to {name!r}"

        elif action == "set_type":
            type_str = action_args.get("type")
            if not type_str:
                return {"error": "action_args must contain 'type'"}
            from .api_types import _parse_function_tinfo

            try:
                tif = _parse_function_tinfo(type_str)
            except ValueError as exc:
                return {"error": str(exc)}
            ok = ida_typeinf.apply_tinfo(ea, tif, ida_typeinf.TINFO_DEFINITE)
            if not ok:
                return {
                    "error": (
                        f"Failed to apply function type at {hex(ea)} for signature "
                        f"{type_str!r}; ensure all referenced types are declared in the "
                        "local type library"
                    )
                }
            applied = f"Set type to {type_str!r}"

        elif action == "set_comment":
            comment = action_args.get("comment")
            if comment is None:
                return {"error": "action_args must contain 'comment'"}
            idaapi.set_cmt(ea, comment, False)
            applied = f"Set comment: {comment!r}"

        else:
            return {"error": f"Unhandled action {action!r}"}
    except Exception as exc:
        return {"error": f"Action {action!r} failed: {exc}"}

    # --- After (invalidate Hex-Rays cache so we see the change) ---
    ida_hexrays.mark_cfunc_dirty(ea)
    after, _ = decompile_function_safe(ea)

    return {
        "before": before,
        "after": after,
        "action_applied": applied,
        "changes_detected": before != after,
    }


# ---------------------------------------------------------------------------
# Tool 4 — trace_data_flow
# ---------------------------------------------------------------------------

_MAX_TRACE_NODES = 200
_MAX_TRACE_EDGES = 500



@tool
@idasync
@tool_timeout(120.0)
def trace_data_flow(
    addr: Annotated[str, "Starting address"],
    direction: Annotated[str, "'forward' (xrefs from) or 'backward' (xrefs to)"] = "forward",
    max_depth: Annotated[int, "Maximum traversal depth"] = 5,
) -> TraceDataFlowResult:
    """Follow cross-references from or to an address, automatically traversing
    multiple hops. Use 'forward' to see where data flows TO (xrefs-from), or
    'backward' to see where data flows FROM (xrefs-to). At each node in the
    traversal, returns the function name, instruction, and whether it's code or
    data. Use this when you find an interesting string, constant, or global and
    want to understand every code path that touches it without manually chaining
    xrefs_to calls. Do not use for call graph traversal — use callgraph for that.
    max_depth controls how many hops to follow (default 5, max 20)."""

    import idaapi
    import idautils
    import idc
    from collections import deque

    if direction not in ("forward", "backward"):
        return {"error": f"direction must be 'forward' or 'backward', got {direction!r}"}

    try:
        start_ea = _resolve_addr(addr)
    except IDAError as exc:
        return {"error": str(exc)}

    if max_depth < 1:
        max_depth = 1
    if max_depth > 20:
        max_depth = 20

    visited: set[int] = set()
    nodes: list[dict] = []
    edges: list[dict] = []
    depth_reached = 0

    # BFS queue: (ea, depth)
    queue: deque[tuple[int, int]] = deque()
    queue.append((start_ea, 0))
    visited.add(start_ea)

    while queue and len(nodes) < _MAX_TRACE_NODES:
        ea, depth = queue.popleft()
        if depth > max_depth:
            continue
        if depth > depth_reached:
            depth_reached = depth

        # Build node info.
        func = idaapi.get_func(ea)
        func_name = idaapi.get_func_name(ea) if func else None
        insn_text = idc.GetDisasm(ea) if idaapi.is_loaded(ea) else None

        # Determine if this address references a global/string.
        name_at = idaapi.get_name(ea)
        node_type = "code"
        if func is None and idaapi.is_loaded(ea):
            node_type = "data"

        nodes.append({
            "addr": hex(ea),
            "func": func_name,
            "instruction": insn_text,
            "type": node_type,
            "name": name_at if name_at else None,
            "depth": depth,
        })

        if depth >= max_depth:
            continue

        # Follow xrefs in the requested direction.
        if direction == "forward":
            xrefs = list(idautils.XrefsFrom(ea, 0))
        else:
            xrefs = list(idautils.XrefsTo(ea, 0))

        for xref in xrefs:
            if len(edges) >= _MAX_TRACE_EDGES:
                break
            target = xref.to if direction == "forward" else xref.frm
            # Classify xref type.
            xtype = "code" if xref.iscode else "data"

            edges.append({
                "from": hex(ea) if direction == "forward" else hex(target),
                "to": hex(target) if direction == "forward" else hex(ea),
                "type": xtype,
            })

            if target not in visited and len(nodes) + len(queue) < _MAX_TRACE_NODES:
                visited.add(target)
                queue.append((target, depth + 1))

    return {
        "start": hex(start_ea),
        "direction": direction,
        "depth_reached": depth_reached,
        "nodes": nodes,
        "edges": edges,
    }


# ---------------------------------------------------------------------------
# Tool 5 — find_xref_path
# ---------------------------------------------------------------------------

_MAX_PATH_NODES = 300
_MAX_PATH_EDGES = 500


class XrefPathEdge(TypedDict):
    from_addr: str
    to_addr: str
    xref_type: str


class XrefPathResult(TypedDict, total=False):
    source: str
    target: str
    paths: list[list[str]]
    path_count: int
    nodes_explored: int
    truncated: bool
    error: str


@tool
@idasync
@tool_timeout(120.0)
def find_xref_path(
    source: Annotated[str, "Starting address or name"],
    target: Annotated[str, "Destination address or name"],
    direction: Annotated[str, "'forward' (source calls/refs target) or 'backward' (target calls/refs source)"] = "forward",
    max_depth: Annotated[int, "Maximum hops (default: 8, max: 15)"] = 8,
    max_paths: Annotated[int, "Maximum paths to return (default: 10, max: 50)"] = 10,
) -> XrefPathResult:
    """Find all cross-reference paths between two addresses.

    Uses BFS to find all paths from source to target via code/data
    cross-references. Useful for answering:
    - "How does data flow from global X to function Y?"
    - "What call chain connects function A to function B?"
    - "How does this import reach the main logic?"

    direction='forward' finds paths where source REACHES target (follow xrefs-from).
    direction='backward' finds paths where target REACHES source (follow xrefs-to).
    """
    if max_depth < 1:
        max_depth = 1
    if max_depth > 15:
        max_depth = 15
    if max_paths < 1:
        max_paths = 1
    if max_paths > 50:
        max_paths = 50

    try:
        src_ea = _resolve_addr(source)
    except IDAError as exc:
        return {"source": source, "target": target, "error": str(exc)}

    try:
        tgt_ea = _resolve_addr(target)
    except IDAError as exc:
        return {"source": source, "target": target, "error": str(exc)}

    if src_ea == tgt_ea:
        return {
            "source": hex(src_ea),
            "target": hex(tgt_ea),
            "paths": [[hex(src_ea)]],
            "path_count": 1,
            "nodes_explored": 1,
            "truncated": False,
        }

    import idaapi
    import idautils
    from collections import deque

    # BFS to find paths (limited)
    queue: deque[tuple[int, list[int]]] = deque()
    queue.append((src_ea, [src_ea]))
    visited_per_depth: dict[int, set[int]] = {}
    found_paths: list[list[int]] = []
    nodes_explored = 0

    while queue and len(found_paths) < max_paths and nodes_explored < _MAX_PATH_NODES:
        ea, path = queue.popleft()
        nodes_explored += 1

        if ea == tgt_ea:
            found_paths.append(path)
            continue

        depth = len(path) - 1
        if depth >= max_depth:
            continue

        # Follow xrefs
        if direction == "forward":
            xrefs = idautils.XrefsFrom(ea, 0)
        else:
            xrefs = idautils.XrefsTo(ea, 0)

        for xref in xrefs:
            if direction == "forward":
                target_ea = xref.to
            else:
                target_ea = xref.frm

            # Don't revisit nodes in the same path (cycle avoidance)
            if target_ea in path:
                continue

            if len(found_paths) >= max_paths:
                break

            new_path = path + [target_ea]
            queue.append((target_ea, new_path))

    truncated = len(found_paths) >= max_paths or nodes_explored >= _MAX_PATH_NODES

    return {
        "source": hex(src_ea),
        "target": hex(tgt_ea),
        "paths": [[hex(a) for a in p] for p in found_paths],
        "path_count": len(found_paths),
        "nodes_explored": nodes_explored,
        "truncated": truncated,
    }


# ---------------------------------------------------------------------------
# Tool 6 — generate_report
# ---------------------------------------------------------------------------

_REPORT_MAX_FUNCS = 500
_REPORT_MAX_STRINGS = 200
_REPORT_MAX_IMPORTS = 200


@tool
@idasync
@tool_timeout(180.0)
def generate_report(
    include_functions: Annotated[bool, "Include function listings (default: true)"] = True,
    include_strings: Annotated[bool, "Include string listings (default: true)"] = True,
    include_imports: Annotated[bool, "Include import listings (default: true)"] = True,
    include_segments: Annotated[bool, "Include segment layout (default: true)"] = True,
    include_entrypoints: Annotated[bool, "Include entry points (default: true)"] = True,
    max_functions: Annotated[int, "Max functions to list (default: 200, max: 500)"] = 200,
    max_strings: Annotated[int, "Max strings to list (default: 100, max: 200)"] = 100,
    max_imports: Annotated[int, "Max imports to list (default: 100, max: 200)"] = 100,
) -> dict:
    """Generate a comprehensive binary analysis report in Markdown.

    Produces a structured Markdown report covering metadata, statistics,
    segments, entry points, functions, strings, and imports. Optimized
    for LLM consumption — paste the output into your AI assistant for
    full binary context without multiple tool calls.

    Customize what to include and limit counts to control output size.
    Large binaries may still produce substantial output — use limits to
    keep within token budgets.
    """
    import ida_nalt
    import idautils
    import ida_segment

    # Metadata
    path = idc.get_idb_path()
    module = ida_nalt.get_root_filename()
    base = idaapi.get_imagebase()
    is_64 = compat.inf_is_64bit()

    input_path = ida_nalt.get_input_file_path()
    md5 = sha256 = "unavailable"
    try:
        with open(input_path, "rb") as f:
            data = f.read()
        md5 = hashlib.md5(data).hexdigest()
        sha256 = hashlib.sha256(data).hexdigest()
    except Exception:
        pass

    # Statistics
    all_func_eas = list(idautils.Functions())
    total = len(all_func_eas)
    named = sum(1 for ea in all_func_eas if not (idc.get_name(ea, 0) or "").startswith("sub_"))
    strings = _get_strings_cache()

    # Segments
    segs = []
    if include_segments:
        for seg_ea in idautils.Segments():
            seg = idaapi.getseg(seg_ea)
            if not seg:
                continue
            perms = []
            if seg.perm & idaapi.SEGPERM_READ:
                perms.append("r")
            if seg.perm & idaapi.SEGPERM_WRITE:
                perms.append("w")
            if seg.perm & idaapi.SEGPERM_EXEC:
                perms.append("x")
            segs.append({
                "name": ida_segment.get_segm_name(seg),
                "start": hex(seg.start_ea),
                "end": hex(seg.end_ea),
                "size": hex(seg.size()),
                "permissions": "".join(perms) or "---",
            })

    # Entry points
    entries = []
    if include_entrypoints:
        entry_count = compat.get_entry_qty()
        for i in range(entry_count):
            ordinal = compat.get_entry_ordinal(i)
            ea = compat.get_entry(ordinal)
            name = compat.get_entry_name(ordinal)
            entries.append({"addr": hex(ea), "name": name, "ordinal": ordinal})

    # Functions
    funcs = []
    if include_functions:
        for ea in all_func_eas[:min(max_functions, _REPORT_MAX_FUNCS)]:
            func = idaapi.get_func(ea)
            if func is None:
                continue
            fname = ida_funcs.get_func_name(ea) or f"sub_{ea:X}"
            size = func.end_ea - func.start_ea
            proto = get_prototype(func)

            # Callee count
            callee_count = 0
            for item_ea in idautils.FuncItems(func.start_ea):
                for xref in idautils.XrefsFrom(item_ea, 0):
                    if xref.type in (idaapi.fl_CF, idaapi.fl_CN):
                        callee_count += 1

            funcs.append({
                "addr": hex(func.start_ea),
                "name": fname,
                "size": size,
                "prototype": proto,
                "callee_count": callee_count,
            })

    # Strings
    strs = []
    if include_strings:
        for ea, s in strings[:min(max_strings, _REPORT_MAX_STRINGS)]:
            strs.append({"addr": hex(ea), "string": s[:200]})

    # Imports
    imps = []
    if include_imports:
        nimps = ida_nalt.get_import_module_qty()
        count = 0
        max_imp = min(max_imports, _REPORT_MAX_IMPORTS)
        for i in range(nimps):
            module_name = ida_nalt.get_import_module_name(i) or "<unnamed>"

            def imp_cb(ea, symbol_name, ordinal):
                nonlocal count
                if count >= max_imp:
                    return False
                name = symbol_name if symbol_name else f"#{ordinal}"
                imps.append({"addr": hex(ea), "name": name, "module": module_name})
                count += 1
                return True

            ida_nalt.enum_import_names(i, imp_cb)
            if count >= max_imp:
                break

    return {
        "metadata": {
            "path": path,
            "module": module,
            "arch": "64-bit" if is_64 else "32-bit",
            "base_address": hex(base),
            "md5": md5,
            "sha256": sha256,
        },
        "statistics": {
            "total_functions": total,
            "named_functions": named,
            "unnamed_functions": total - named,
            "total_strings": len(strings),
        },
        "segments": segs,
        "entry_points": entries,
        "functions": funcs,
        "strings": strs,
        "imports": imps,
    }


# ---------------------------------------------------------------------------
# Tool 7 — search_batch (unified multi-criteria search)
# ---------------------------------------------------------------------------

@tool
@idasync
@tool_timeout(120.0)
def search_batch(
    text: Annotated[str | None, "Regex/text to search in strings"] = None,
    bytes_pattern: Annotated[str | None, "Byte pattern (e.g. '48 8B ?? 48')"] = None,
    function_name: Annotated[str | None, "Glob/regex for function names"] = None,
    import_name: Annotated[str | None, "Glob/regex for import names"] = None,
    decompile_text: Annotated[str | None, "Text to search in decompiled pseudocode"] = None,
    limit: Annotated[int, "Max results per category (default: 30)"] = 30,
) -> dict:
    """Unified multi-criteria search across different data types.

    Run multiple search types in a single call and get categorized results.
    Each criteria is optional — only the ones you provide will be searched.
    This saves multiple round-trips when you need to explore different aspects
    of the binary simultaneously.

    Example: search for functions named 'init*' AND strings matching 'error'
    AND imports matching 'Create*' in one call.
    """
    if limit <= 0:
        limit = 30
    if limit > 100:
        limit = 100

    results: dict[str, Any] = {}
    strings = _get_strings_cache()

    # Text search
    if text:
        try:
            hits = []
            rx = re.compile(text, re.IGNORECASE)
            for ea, s in strings:
                if rx.search(s):
                    hits.append({"addr": hex(ea), "string": s[:200]})
                    if len(hits) >= limit:
                        break
            results["strings"] = {"count": len(hits), "matches": hits}
        except re.error as e:
            results["strings"] = {"error": str(e), "count": 0, "matches": []}

    # Byte pattern search
    if bytes_pattern:
        try:
            patterns = normalize_list_input(bytes_pattern)
            all_hits: list[dict] = []
            for pat in patterns:
                pat = pat.strip()
                if not pat:
                    continue
                for ea, _size in ida_search.find_binary(
                    idaapi.cvar.inf.min_ea,
                    idaapi.cvar.inf.max_ea,
                    pat,
                    idaapi.SEARCH_DOWN,
                    1,
                ):
                    all_hits.append({"addr": hex(ea), "pattern": pat})
                    if len(all_hits) >= limit:
                        break
                if len(all_hits) >= limit:
                    break
            results["bytes"] = {"count": len(all_hits), "matches": all_hits}
        except Exception as e:
            results["bytes"] = {"error": str(e), "count": 0, "matches": []}

    # Function name search
    if function_name:
        try:
            matches = []
            for ea in idautils.Functions():
                fname = ida_funcs.get_func_name(ea) or ""
                if fnmatch.fnmatch(fname.lower(), function_name.lower()):
                    matches.append({"addr": hex(ea), "name": fname})
                    if len(matches) >= limit:
                        break
            results["functions"] = {"count": len(matches), "matches": matches}
        except Exception as e:
            results["functions"] = {"error": str(e), "count": 0, "matches": []}

    # Import search
    if import_name:
        try:
            matches = []
            nimps = ida_nalt.get_import_module_qty()
            for i in range(nimps):
                module = ida_nalt.get_import_module_name(i) or "<unnamed>"

                def _imp_cb(ea, sym, ordinal, _mod=module):
                    name = sym if sym else f"#{ordinal}"
                    if fnmatch.fnmatch(name.lower(), import_name.lower()):
                        matches.append({"addr": hex(ea), "name": name, "module": _mod})
                    return len(matches) < limit

                ida_nalt.enum_import_names(i, _imp_cb)
                if len(matches) >= limit:
                    break
            results["imports"] = {"count": len(matches), "matches": matches}
        except Exception as e:
            results["imports"] = {"error": str(e), "count": 0, "matches": []}

    # Decompile text search (lighter version — just function names)
    if decompile_text:
        try:
            needle = decompile_text.lower()
            matches = []
            for ea in idautils.Functions():
                code, _err = decompile_function_safe(ea, include_addresses=False)
                if code and needle in code.lower():
                    fname = ida_funcs.get_func_name(ea) or f"sub_{ea:X}"
                    # Get first matching line as snippet
                    snippet = ""
                    for line in code.split("\n"):
                        if needle in line.lower():
                            snippet = line.strip()[:200]
                            break
                    matches.append({"addr": hex(ea), "name": fname, "snippet": snippet})
                    if len(matches) >= limit:
                        break
            results["decompile"] = {"count": len(matches), "matches": matches}
        except Exception as e:
            results["decompile"] = {"error": str(e), "count": 0, "matches": []}

    return results
