from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    return {"Ping": "Pong"}

class Node(BaseModel):
    id: str

class Edge(BaseModel):
    source: str
    target: str

class Pipeline(BaseModel):
    nodes: List[Node]
    edges: List[Edge]

@app.post("/pipelines/parse")
def parse_pipeline(pipeline: Pipeline):
    num_nodes = len(pipeline.nodes)
    num_edges = len(pipeline.edges)

    # ---- Build adjacency list ----
    graph = {}
    for node in pipeline.nodes:
        graph[node.id] = []

    for edge in pipeline.edges:
        graph[edge.source].append(edge.target)

    # ---- DAG check using DFS ----
    visited = set()
    rec_stack = set()

    def dfs(node):
        if node in rec_stack:
            return False  # cycle found
        if node in visited:
            return True

        visited.add(node)
        rec_stack.add(node)

        for neighbour in graph.get(node, []):
            if not dfs(neighbour):
                return False

        rec_stack.remove(node)
        return True

    is_dag = True
    for node in graph:
        if node not in visited:
            if not dfs(node):
                is_dag = False
                break

    return {
        "num_nodes": num_nodes,
        "num_edges": num_edges,
        "is_dag": is_dag
    }
