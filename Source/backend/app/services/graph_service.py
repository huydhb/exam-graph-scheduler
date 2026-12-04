"""Điều phối dựng đồ thị xung đột (F02) và thành phần liên thông BFS (F03)."""

from __future__ import annotations

import sqlite3

from app.algorithms.bfs_components import connected_components
from app.repositories import run_repo
from app.schemas.graph import ConflictEdge, GraphMetrics, GraphResponse, SubjectNode
from app.services.common import load_graph, resolve_run_row


def get_graph_response(
    conn: sqlite3.Connection,
    *,
    dataset_id: str | None = None,
    run_id: str | None = None,
) -> GraphResponse:
    ds_id, run_row = resolve_run_row(conn, dataset_id=dataset_id, run_id=run_id)
    graph, _ = load_graph(conn, ds_id)

    color_map: dict[str, int] = {}
    rooms_by_subject: dict[str, list[str]] = {}
    algorithm: str | None = None
    if run_row is not None:
        rid = run_row["run_id"]
        algorithm = run_row["algorithm"]
        color_map = run_repo.load_run_coloring(conn, rid)
        for alloc in run_repo.load_run_allocations(conn, rid):
            if alloc["room_id"] is not None:
                rooms_by_subject.setdefault(alloc["subject_id"], []).append(alloc["room_id"])

    nodes = [
        SubjectNode(
            id=v,
            name=graph.names[v],
            student_count=graph.student_count[v],
            degree=graph.degree(v),
            color_id=color_map.get(v),
            room_ids=rooms_by_subject.get(v, []),
        )
        for v in graph.order
    ]
    edges = [
        ConflictEdge(source=u, target=v, weight=w)
        for u, v, w in graph.edge_list()
    ]
    metrics = GraphMetrics(
        vertices=len(graph.order),
        edges=len(edges),
        density=round(graph.density(), 4),
        max_degree=graph.max_degree(),
        isolated=graph.isolated(),
    )
    return GraphResponse(
        nodes=nodes,
        edges=edges,
        metrics=metrics,
        components=connected_components(graph),
        algorithm=algorithm,  # type: ignore[arg-type]
    )
