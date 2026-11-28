"""Starter ontology. P1 owns this file after the bootstrap.

Rankers may use aliases, parent and family. Only data/gen.py may use hidden_aliases.
"""

SKILLS = {
    "python": {"aliases": ["python", "python3"], "hidden_aliases": ["django", "fastapi"],
               "parent": "python_web", "family": "backend"},
    "postgresql": {"aliases": ["postgresql", "postgres"], "hidden_aliases": ["psql", "pl/pgsql"],
                   "parent": "databases", "family": "backend"},
    "docker": {"aliases": ["docker", "dockerfile"], "hidden_aliases": ["containerization", "oci images"],
               "parent": "containers", "family": "devops"},
    "kubernetes": {"aliases": ["k8s", "kubernetes"], "hidden_aliases": ["eks", "container orchestration"],
                   "parent": "containers", "family": "devops"},
    "react": {"aliases": ["react", "reactjs"], "hidden_aliases": ["next.js", "jsx"],
              "parent": "ui_frameworks", "family": "frontend"},
    "typescript": {"aliases": ["typescript", "ts"], "hidden_aliases": ["tsx", "angular"],
                   "parent": "typed_javascript", "family": "frontend"},
    "spark": {"aliases": ["spark", "pyspark"], "hidden_aliases": ["databricks", "structured streaming"],
              "parent": "big_data", "family": "data"},
    "pytorch": {"aliases": ["pytorch", "torch"], "hidden_aliases": ["torchvision", "lightning"],
                "parent": "deep_learning", "family": "ml"},
}
