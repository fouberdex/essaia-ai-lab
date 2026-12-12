"""Validate the course manifest, site, and notebooks. Use --sync to refresh generated cells."""

import argparse
import ast
import base64
import gzip
from html.parser import HTMLParser
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
import tempfile
from urllib.parse import quote, unquote, urlsplit

import nbformat

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)

CREDENTIAL = re.compile(
    r"(?:gh[pousr]_[A-Za-z0-9]{25,}|github_pat_[A-Za-z0-9_]{35,}|"
    r"AIza[A-Za-z0-9_-]{35}|-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----|"
    r"""(?:api[_-]?key|access[_-]?token|client[_-]?secret|password)\s*[:=]\s*["'][^"']{12,}["'])""",
    re.I,
)
GENERIC_COLAB = re.compile(r"""https://colab\.research\.google\.com/?(?=["'\s)<]|$)""")
RESOURCE_ID = re.compile(r"c\d{2}")
SOURCE = "essaia-generated"
errors = []


def require(condition, message):
    if not condition:
        errors.append(message)


def checked_path(value, suffix=None):
    path = PurePosixPath(value)
    require(not path.is_absolute() and ".." not in path.parts and "\\" not in value
            and Path(value).resolve().is_relative_to(ROOT), f"Chemin invalide : {value}")
    require(Path(value).is_file(), f"Fichier absent : {value}")
    cursor = ROOT
    for part in path.parts:
        if not cursor.is_dir() or part not in {entry.name for entry in cursor.iterdir()}:
            require(False, f"Casse ou chemin incorrect : {value}")
            break
        cursor /= part
    if suffix:
        require(path.suffix == suffix, f"Extension attendue {suffix} : {value}")
    return Path(value)


def colab_url(repository, path):
    ref = quote(repository["branch"], safe="")
    return (f"https://colab.research.google.com/github/{repository['owner']}/"
            f"{repository['name']}/blob/{ref}/{quote(path)}")


def generated_cells(manifest, chapter):
    config = chapter["moodle"]
    origin = manifest["moodle"]["origin"]
    instructions = f"{origin}/mod/page/view.php?id={config['instructions_id']}"
    assignment = config["assignment_id"]
    guide = manifest["pages_url"] + manifest["student_guide"]
    depots = f"[Déposer le travail sur Moodle]({origin}/mod/assign/view.php?id={assignment})." if assignment else (
        "Vérifiez l’activité de remise dans la section Moodle du chapitre.")
    if assignment and config["assignment_visibility"] == "hidden":
        depots += " Le devoir est en préparation et son accès est réservé à l’équipe enseignante."
    export = "Pour ce TP, joignez aussi le CSV brut. Placez le dictionnaire et l’audit dans le notebook.\n\n" if "csv" in chapter["deliverables"]["formats"] else ""
    submit = nbformat.v4.new_markdown_cell(
        f"## Enregistrer et déposer le travail\n\n"
        f"Enregistrez la copie dans Drive et téléchargez le fichier **.ipynb** depuis le menu Fichier. "
        f"{export}{depots}\n\n[Consignes du TP]({instructions}) · [Guide étudiant]({guide})",
        id="essaia-submission", metadata={"tags": [SOURCE]},
    )
    if not chapter["datasets"]:
        data_note = "Cette activité utilise les valeurs et les variables décrites dans l’exemple."
        data_cells = []
    else:
        path, = chapter["datasets"]
        csv_text = Path(path).read_text(encoding="utf-8")
        data_note = (f"Le jeu synthétique [`{Path(path).name}`]({manifest['pages_url']}{path}) "
                     "est intégré ci-dessous à partir du CSV de référence. "
                     "Exécutez cette cellule pour créer `dataset.csv` dans le runtime Colab.")
        data_cells = [nbformat.v4.new_code_cell(
            'from pathlib import Path\n\n'
            f'Path("dataset.csv").write_bytes({csv_text.encode("utf-8")!r})',
            id="essaia-csv", metadata={"tags": [SOURCE]},
        )]
    data_title = nbformat.v4.new_markdown_cell("## Données\n\n" + data_note,
                                              id="essaia-data", metadata={"tags": [SOURCE]})
    return [data_title, *data_cells], submit


def read_notebook(path):
    nb = nbformat.read(path, as_version=4)
    nbformat.validate(nb)
    for cell in nb.cells:
        if cell.cell_type == "code":
            ast.parse(cell.source)
            require(not re.search(r"[A-Za-z]:\\\\|/content/drive|drive\.mount\(", cell.source),
                    f"Chemin local ou Drive dans {path}")
    return nb


def check_chapters(manifest, book, *, sync=False, strict=False):
    paths, ids, assignments = set(), set(), set()
    chapters = manifest["chapters"]
    repository = manifest["repository"]
    require(len(chapters) == len(book), "Le manuel et le manifeste ont un nombre de chapitres différent")
    for chapter, lesson in zip(chapters, book):
        cid = chapter["id"]
        require(RESOURCE_ID.fullmatch(cid) and cid not in ids, f"Identifiant incorrect ou en double : {cid}")
        ids.add(cid)
        for field in ("id", "title", "objective"):
            require(chapter[field] == lesson[field], f"{cid} : {field} diffère du manuel")
        require(chapter["deliverables"]["description"] == lesson["deliverable"], f"{cid} : livrable différent")
        formats = chapter["deliverables"]["formats"]
        require("ipynb" in formats and len(formats) == len(set(formats)), f"{cid} : formats invalides")
        for field in ("section_id", "support_id", "instructions_id", "zip_id", "help_id"):
            value = chapter["moodle"][field]
            require(type(value) is int and value > 0, f"{cid} : {field} invalide")
        assignment = chapter["moodle"]["assignment_id"]
        visibility = chapter["moodle"]["assignment_visibility"]
        require(visibility in {"hidden", "visible", "unknown"}, f"{cid} : visibilité invalide")
        if assignment is None:
            print(f"BLOCKED {cid}: Moodle assignment mapping missing")
            require(not strict, f"{cid} : activité Devoir manquante")
        else:
            require(type(assignment) is int and assignment > 0 and assignment not in assignments,
                    f"{cid} : ID de devoir invalide ou en double")
            assignments.add(assignment)
        for data_path in chapter["datasets"]:
            checked_path(data_path, ".csv")
        path = checked_path(chapter["notebook"]["path"], ".ipynb")
        require(path not in paths, f"Notebook en double : {path}")
        paths.add(path)
        url = colab_url(repository, path.as_posix())
        require(unquote(urlsplit(url).path.split("/blob/", 1)[-1]) ==
                f"{repository['branch']}/{path.as_posix()}", f"URL Colab invalide : {cid}")
        nb = read_notebook(path)
        require(chapter["title"] in nb.cells[0].source and chapter["objective"] in nb.cells[0].source,
                f"Titre ou objectif incohérent : {cid}")
        require(nb.metadata.essaia == {"chapter_id": cid, "version": chapter["notebook"]["version"]},
                f"Version de notebook incohérente : {cid}")
        nb.cells = [cell for cell in nb.cells if SOURCE not in cell.metadata.get("tags", [])]
        data_cells, submit = generated_cells(manifest, chapter)
        nb.cells[1:1] = data_cells
        nb.cells.append(submit)
        nbformat.validate(nb)
        if sync:
            nbformat.write(nb, path)
        else:
            require(nb == nbformat.read(path, as_version=4), f"Cellules à actualiser : {path} (--sync)")
        print(f"STATICALLY VALIDATED {cid}: {url}")
    return paths, ids


def check_legacy(manifest, paths, ids):
    for legacy in manifest["legacy_notebooks"]:
        ident = legacy["id"]
        path = checked_path(legacy["path"], ".ipynb")
        require(legacy["chapter_id"] in ids and path not in paths, f"TP historique mal référencé : {ident}")
        paths.add(path)
        dataset, = legacy["datasets"]
        data = checked_path(dataset, ".csv")
        nb = read_notebook(path)
        encoded = [node.value for node in ast.walk(ast.parse(nb.cells[2].source))
                   if isinstance(node, ast.Constant) and isinstance(node.value, str) and len(node.value) > 1000]
        embedded = gzip.decompress(base64.b64decode(encoded[0]))
        require(embedded.decode("utf-8").splitlines() == data.read_text(encoding="utf-8").splitlines(),
                f"Jeu intégré différent du CSV : {path}")
    require(paths == set(Path("notebooks").rglob("*.ipynb")), "Inventaire des notebooks incomplet")


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        self.links.extend(attributes[key] for key in ("href", "src") if attributes.get(key))
        if "id" in attributes:
            self.ids.add(attributes["id"])


def check_site():
    pages = {path: Links() for path in Path(".").glob("*.html")}
    for path, parser in pages.items():
        parser.feed(path.read_text(encoding="utf-8"))
    for path, parser in pages.items():
        for link in parser.links:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            target = path.parent / unquote(url.path) if url.path else path
            if target.is_dir():
                target /= "index.html"
            checked_path(target.as_posix())
            if url.fragment and target in pages and target.name != "index.html":
                require(url.fragment in pages[target].ids, f"Ancre absente : {link}")
    for path in [*pages, Path("assets/course-manifest.json"), Path("assets/course-links.js"),
                 *Path("notebooks").rglob("*.ipynb")]:
        source = path.read_text(encoding="utf-8")
        require(not GENERIC_COLAB.search(source), f"URL Colab générique : {path}")
        require(not CREDENTIAL.search(source), f"Secret potentiel : {path}")


def execute(paths):
    from nbclient import NotebookClient
    from nbclient.exceptions import CellExecutionError, CellTimeoutError

    for path in sorted(paths):
        with tempfile.TemporaryDirectory(prefix="essaia-") as directory:
            nb = nbformat.read(path, as_version=4)
            try:
                NotebookClient(nb, timeout=150, kernel_name="python3",
                               resources={"metadata": {"path": directory}}).execute()
            except (CellExecutionError, CellTimeoutError) as error:
                require(False, f"Exécution échouée dans {path} ({type(error).__name__})")
                continue
            exported = Path(directory) / path.name
            nbformat.write(nb, exported)
            nbformat.validate(nbformat.read(exported, as_version=4))
            print(f"PASS {path}: Jupyter CPU, export .ipynb valide", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sync", action="store_true")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--require-moodle", action="store_true")
    args = parser.parse_args()
    try:
        manifest = json.loads(Path("assets/course-manifest.json").read_text(encoding="utf8"))
        repository = manifest["repository"]
        for field in ("owner", "name", "branch"):
            require(re.fullmatch(r"[A-Za-z0-9_.-]+", repository[field]), f"Dépôt : {field} invalide")
        require(manifest["pages_url"] == f"https://{repository['owner']}.github.io/{repository['name']}/",
                "URL Pages incohérente")
        require(urlsplit(manifest["moodle"]["origin"]).scheme == "https", "Moodle doit utiliser HTTPS")
        require(type(manifest["moodle"]["course_id"]) is int, "ID de cours Moodle invalide")
        checked_path(manifest["student_guide"], ".html")
        source = Path("index.html").read_text(encoding="utf8")
        book, _ = json.JSONDecoder().raw_decode(source.split("const BOOK=", 1)[1])
        paths, ids = check_chapters(manifest, book["chapters"], sync=args.sync, strict=args.require_moodle)
        check_legacy(manifest, paths, ids)
        check_site()
        if args.execute and not errors:
            execute(paths)
    except (KeyError, ValueError, IndexError, OSError, TypeError, SyntaxError,
            nbformat.reader.NotJSONError, nbformat.ValidationError) as error:
        print(f"FAIL: {type(error).__name__} during validation", file=sys.stderr)
        return 1
    for error in errors:
        print(f"FAIL: {error}", file=sys.stderr)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
