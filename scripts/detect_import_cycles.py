#!/usr/bin/env python3
"""
Détection de cycles d'import dans un projet Python.

Exemples d'utilisation :
    python detect_import_cycles.py src
    python detect_import_cycles.py src --prefix handlers
    python detect_import_cycles.py src --prefix schemas --prefix handlers
"""

import argparse
import ast
import os
from collections import defaultdict
from typing import Dict, List, Set, Tuple


def find_python_files(root: str) -> List[str]:
    py_files = []
    for dirpath, dirnames, filenames in os.walk(root):
        # Ignore dossiers classiques à exclure
        dirnames[:] = [
            d
            for d in dirnames
            if d not in {".git", ".venv", "venv", "__pycache__", ".mypy_cache", ".pytest_cache"}
        ]
        for f in filenames:
            if f.endswith(".py"):
                py_files.append(os.path.join(dirpath, f))
    return py_files


def module_name_from_path(root: str, path: str) -> str:
    """
    Convertit un chemin vers un nom de module Python, relatif au `root`.
    Ex:
        root = /projet/src
        path = /projet/src/handlers/astro.py  -> handlers.astro
        path = /projet/src/handlers/__init__.py -> handlers
    """
    rel = os.path.relpath(path, root)
    rel_no_ext = rel[:-3]  # enlever ".py"
    parts = rel_no_ext.split(os.sep)
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def resolve_relative_import(module: str, level: int, name: str | None) -> str | None:
    """
    Résout un import relatif en nom de module absolu.
    module = module courant (ex: "handlers.astro.sub")
    level = profondeur de ".."
    name = partie droite dans "from ....x import ..."
    """
    if level == 0:
        return name

    parts = module.split(".")
    if len(parts) < level:
        # import relatif mal formé ou hors du package root
        return None
    base = parts[:-level]  # on remonte level niveaux
    if name:
        base.append(name)
    if not base:
        return None
    return ".".join(base)


def parse_imports_for_module(path: str, module: str) -> Set[str]:
    """
    Analyse un fichier Python et retourne les modules importés (noms de module).
    """
    with open(path, "r", encoding="utf-8") as f:
        try:
            tree = ast.parse(f.read(), filename=path)
        except SyntaxError:
            # On ignore les fichiers invalides
            return set()

    imports: Set[str] = set()

    for node in ast.walk(tree):
        # import x, import x.y as z
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name:
                    imports.add(alias.name)

        # from x import y, from .x import y, from .. import y, etc.
        elif isinstance(node, ast.ImportFrom):
            module_name = node.module  # peut être None
            if node.level and node.level > 0:
                resolved = resolve_relative_import(module, node.level, module_name)
            else:
                resolved = module_name

            if resolved:
                imports.add(resolved)

    return imports


def build_dependency_graph(root: str) -> Dict[str, Set[str]]:
    """
    Construit un graphe de dépendances :
        graph[module] = set(des modules importés)
    pour tous les fichiers sous `root`.
    """
    py_files = find_python_files(root)
    module_for_path: Dict[str, str] = {}
    for path in py_files:
        mod = module_name_from_path(root, path)
        module_for_path[path] = mod

    # Ensemble de tous les modules du projet
    project_modules: Set[str] = set(module_for_path.values())

    graph: Dict[str, Set[str]] = defaultdict(set)

    for path, module in module_for_path.items():
        imported_modules = parse_imports_for_module(path, module)
        for imported in imported_modules:
            # Cas "handlers.astro" -> on conserve le nom complet
            # Si le module importé est dans notre projet, on ajoute l'arête
            # Sinon on ignore (dépendance externe, stdlib, etc.)
            # On essaie d'associer par préfixe si possible.
            candidates = [m for m in project_modules if m == imported or m.startswith(imported + ".")]
            if candidates:
                # On prend le candidat le plus spécifique (plus long)
                target = max(candidates, key=len)
                graph[module].add(target)
        # S'assurer que le module apparaît dans le graphe, même sans imports
        graph.setdefault(module, set())

    return graph


def find_cycles(graph: Dict[str, Set[str]], prefixes: List[str] | None = None) -> List[List[str]]:
    """
    Détecte tous les cycles simples dans le graphe.
    `prefixes` permet de filtrer les modules (ex: ["handlers", "schemas"]).

    Retourne une liste de cycles, chaque cycle étant une liste de modules.
    """

    # Filtrage optionnel des noeuds par préfixe
    if prefixes:
        def keep_node(n: str) -> bool:
            return any(n == p or n.startswith(p + ".") for p in prefixes)

        nodes = {n for n in graph.keys() if keep_node(n)}
    else:
        nodes = set(graph.keys())

    # On filtre aussi les arrêtes
    filtered_graph: Dict[str, Set[str]] = {}
    for u in nodes:
        filtered_graph[u] = {v for v in graph.get(u, set()) if v in nodes}

    cycles: Set[Tuple[str, ...]] = set()
    temp_stack: List[str] = []
    visited: Set[str] = set()

    def dfs(node: str, stack_set: Set[str]):
        visited.add(node)
        temp_stack.append(node)
        stack_set.add(node)

        for neigh in filtered_graph.get(node, []):
            if neigh not in stack_set:
                if neigh not in visited:
                    dfs(neigh, stack_set)
            else:
                # Cycle trouvé -> extraire la portion du stack
                idx = temp_stack.index(neigh)
                cycle = temp_stack[idx:]
                # Normaliser pour éviter les doublons:
                # rotation pour mettre le plus petit nom lexicographique en premier
                min_idx = min(range(len(cycle)), key=lambda i: cycle[i])
                norm_cycle = tuple(cycle[min_idx:] + cycle[:min_idx])
                cycles.add(norm_cycle)

        temp_stack.pop()
        stack_set.remove(node)

    for n in nodes:
        if n not in visited:
            dfs(n, set())

    # On retourne les cycles sous forme de listes
    return [list(c) for c in sorted(cycles)]


def main():
    parser = argparse.ArgumentParser(description="Détection de cycles d'import dans un projet Python.")
    parser.add_argument(
        "root",
        help="Racine du code (par ex. 'src', ou '.' si les modules sont à la racine du projet).",
    )
    parser.add_argument(
        "--prefix",
        action="append",
        default=[],
        help=(
            "Limiter l'analyse aux modules dont le nom commence par ce(s) préfixe(s). "
            "Peut être utilisé plusieurs fois (ex: --prefix handlers --prefix schemas)."
        ),
    )
    args = parser.parse_args()

    root = os.path.abspath(args.root)
    graph = build_dependency_graph(root)

    prefixes = args.prefix if args.prefix else None
    cycles = find_cycles(graph, prefixes=prefixes)

    if not cycles:
        print("Aucun cycle d'import détecté.")
        return

    print(f"{len(cycles)} cycle(s) d'import détecté(s) :\n")
    for i, cycle in enumerate(cycles, start=1):
        print(f"Cycle #{i}:")
        for j in range(len(cycle)):
            src = cycle[j]
            dst = cycle[(j + 1) % len(cycle)]
            print(f"  {src}  ->  {dst}")
        print()


if __name__ == "__main__":
    main()
