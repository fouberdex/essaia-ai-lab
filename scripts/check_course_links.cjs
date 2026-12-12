"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

const manifest = JSON.parse(fs.readFileSync("assets/course-manifest.json", "utf8"));
const context = vm.createContext({
    URL,
    fetch: async path => {
        assert.equal(path, "assets/course-manifest.json");
        return { ok: true, json: async () => manifest };
    },
});
vm.runInContext(fs.readFileSync("assets/course-links.js", "utf8"), context);

(async () => {
    assert.equal(await vm.runInContext("courseManifest", context), manifest);
    const { owner, name, branch } = manifest.repository;
    const base = `https://colab.research.google.com/github/${owner}/${name}/blob/`;
    for (const chapter of manifest.chapters) {
        const links = context.courseLinks(manifest, chapter);
        assert.equal(decodeURI(links.colab), `${base}${branch}/${chapter.notebook.path}`);
        assert.equal(links.chapter, new URL(`#cours-${chapter.id}`, manifest.pages_url).href);
        assert.equal(links.support, `${manifest.moodle.origin}/mod/resource/view.php?id=${chapter.moodle.support_id}`);
        assert.equal(links.instructions, `${manifest.moodle.origin}/mod/page/view.php?id=${chapter.moodle.instructions_id}`);
        assert.equal(links.assignment, chapter.moodle.assignment_id
            ? `${manifest.moodle.origin}/mod/assign/view.php?id=${chapter.moodle.assignment_id}`
            : null);
        console.log(`STATICALLY VALIDATED browser URLs ${chapter.id}`);
    }
    const example = { ...manifest.chapters[0], notebook: { path: "notebooks/cours/exemple à lire.ipynb" } };
    const encoded = context.courseLinks(manifest, example, "review/with space").colab;
    assert.equal(encoded, `${base}review%2Fwith%20space/notebooks/cours/exemple%20%C3%A0%20lire.ipynb`);
})().catch(error => {
    console.error(error.message);
    process.exitCode = 1;
});
