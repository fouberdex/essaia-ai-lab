"use strict";

const courseManifest = fetch("assets/course-manifest.json").then(response => {
    if (!response.ok) throw new Error(`Manifeste indisponible (HTTP ${response.status})`);
    return response.json();
});

function courseLinks(manifest, chapter, branch = manifest.repository.branch) {
    const { owner, name } = manifest.repository;
    const encodePath = path => path.split("/").map(encodeURIComponent).join("/");
    const moodle = manifest.moodle.origin;
    const id = chapter.moodle.assignment_id;
    return {
        chapter: new URL(`#cours-${chapter.id}`, manifest.pages_url).href,
        support: `${moodle}/mod/resource/view.php?id=${chapter.moodle.support_id}`,
        instructions: `${moodle}/mod/page/view.php?id=${chapter.moodle.instructions_id}`,
        colab: `https://colab.research.google.com/github/${owner}/${name}/blob/${encodeURIComponent(branch)}/${encodePath(chapter.notebook.path)}`,
        assignment: id ? `${moodle}/mod/assign/view.php?id=${id}` : null,
    };
}

function courseResourceLink(label, href, download = false) {
    const link = document.createElement("a");
    link.className = "btn";
    link.href = href;
    link.textContent = label;
    if (download) link.download = "";
    return link;
}
