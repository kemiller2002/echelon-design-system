#!/usr/bin/env python3
"""Proves the theme reproduces Forma v0.14.0's Echelon output (EDS-ADR-002).

    python tools/forma_parity.py --forma /path/to/forma-v0.14.0 --release DIR

--forma   a clean Forma checkout at v0.14.0 (read only)
--release a directory holding the Forma v0.14.0 release assets named in
          tests/fixtures/forma-v0.14.0-release.json (hashes are checked first)

The script builds the theme against the v0.14.0 checkout into a temporary
directory (independent of the committed pin) and checks:

1. theme sources: echelon.brand.json, the marketing tokens, every carried
   primitive and the rendered theme CSS equal Forma 0.14.0's sources, apart
   from identity.assets, the token file's $description and the owner-approved
   values listed in tests/fixtures/approved-brand-deviations.json (the five
   brand values; for marketing, three repointed role references, two changed
   and three added primitives, each stated exactly);
2. dist/echelon.css is byte-identical to dist/brands/echelon.css in the
   release tarball and to BrandCompiler's output for Forma's own manifest,
   apart from the owner-approved colour values listed in
   tests/fixtures/approved-brand-deviations.json (exact property, old and new
   value; nothing else may differ);
3. marketing: dist/echelon-marketing.css differs from the release's
   forma-marketing-theme-echelon.css only in comment lines and the approved
   colour values (same exact property, old and new value), and
   forma-marketing.css followed by dist/echelon-marketing.css has exactly the
   CSS of forma-echelon-marketing.css (identical after removing comments and
   blank lines), again apart from the approved colour values.
"""
import argparse
import hashlib
import json
import pathlib
import re
import sys
import tarfile
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_theme  # noqa: E402

REFERENCE = json.loads((ROOT / "tests/fixtures/forma-v0.14.0-release.json").read_text())
_APPROVED_FILE = json.loads((ROOT / "tests/fixtures/approved-brand-deviations.json").read_text())
APPROVED = _APPROVED_FILE["deviations"]
MARKETING = _APPROVED_FILE["marketing"]
MARKETING_CSS = _APPROVED_FILE["marketingCssDeviations"]


def css_triples(deviations: list[dict]) -> frozenset:
    """(property, from, to) triples of approved deviations (pure)."""
    return frozenset((f"color-{d['group']}-{d['key']}", d["from"], d["to"]) for d in deviations)


def with_deviations(manifest: dict) -> dict:
    """Forma's manifest with every owner-approved token value applied (pure; the input is not changed)."""
    updated = json.loads(json.dumps(manifest))
    for d in APPROVED:
        group = updated["themes"][d["theme"]]["color"][d["group"]]
        assert group[d["key"]] == d["from"], f"approved deviation {d} does not start from Forma 0.14.0's value"
        group[d["key"]] = d["to"]
    return updated


def srgb_value(hex_: str) -> dict:
    """The primitive $value Forma's token files use for a hex colour (pure)."""
    return {"colorSpace": "srgb", "components": [round(int(hex_[i:i + 2], 16) / 255, 6) for i in (1, 3, 5)],
            "alpha": 1, "hex": hex_}


def with_marketing_deviations(tokens: dict) -> dict:
    """Forma's marketing token file with the owner-approved role repoints applied (pure)."""
    updated = json.loads(json.dumps(tokens))
    for r in MARKETING["tokenRepoints"]:
        node = get(updated, r["path"].split("."))
        assert node["$value"] == r["from"], f"approved repoint {r} does not start from Forma 0.14.0's reference"
        node["$value"] = r["to"]
    return updated


def with_primitive_deviations(primitives: dict) -> dict:
    """Forma's primitives with the approved in-place changes and additions applied (pure)."""
    updated = json.loads(json.dumps(primitives))
    for c in MARKETING["primitiveChanges"]:
        entry = updated[c["group"]][c["key"]]
        assert entry["$value"]["hex"] == c["from"], f"approved primitive change {c} does not start from Forma 0.14.0's value"
        entry["$value"] = srgb_value(c["to"])
    for a in MARKETING["primitiveAdditions"]:
        assert a["key"] not in updated[a["group"]], f"approved primitive {a['key']} already exists in Forma 0.14.0"
        updated[a["group"]][a["key"]] = {"$description": a["description"], "$value": srgb_value(a["hex"])}
    return updated


def line_deltas(ref_lines: list[str], built_lines: list[str], comments_ok: bool = False,
                extra: frozenset = frozenset()) -> list[str]:
    """Differences between two CSS line lists that are not approved deviations (empty when only approved ones differ).

    An approved difference is a custom-property line whose name, old value and new value are one of the
    approved (property, from, to) triples, plus those in `extra` (the marketing-only deltas of 1.1.3);
    with comments_ok, a pair of one-line comments may also differ."""
    allowed = css_triples(APPROVED) | extra
    if len(ref_lines) != len(built_lines):
        return [f"line count {len(ref_lines)} != {len(built_lines)}"]

    def parsed(line):
        m = re.fullmatch(r"\s*--(?:ef|forma)-([a-z0-9-]+): (#[0-9a-f]{6});", line)
        return m.groups() if m else None

    def unapproved(pair):
        a, b = pair
        if a == b:
            return False
        if comments_ok and re.fullmatch(r"/\*.*\*/", a) and re.fullmatch(r"/\*.*\*/", b):
            return False
        pa, pb = parsed(a), parsed(b)
        return not (pa and pb and pa[0] == pb[0] and (pa[0], pa[1], pb[1]) in allowed)

    return [f"{a.strip()} -> {b.strip()}" for a, b in zip(ref_lines, built_lines) if unapproved((a, b))]


def approved_css_deltas(reference: str, built: str) -> list[str]:
    """line_deltas for two CSS texts."""
    return line_deltas(reference.split("\n"), built.split("\n"))


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def css_only(text: str) -> list[str]:
    """Non-blank lines after removing comments: the CSS a browser parses."""
    stripped = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return [line for line in stripped.split("\n") if line.strip()]


def after_header(text: str) -> str:
    """Body of a bundler-style artifact: everything after the '/*! ... */' header and its blank line."""
    if not text.startswith("/*!"):
        raise ValueError("artifact does not start with a '/*!' header")
    end = text.index("*/\n") + 3
    assert text[end] == "\n", "header must be followed by one blank line"
    return text[end + 1:]


def get(obj, path):
    for key in path:
        obj = obj[key]
    return obj


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--forma", required=True, type=pathlib.Path)
    parser.add_argument("--release", required=True, type=pathlib.Path)
    args = parser.parse_args(argv)
    forma, release = args.forma.resolve(), args.release.resolve()
    failures: list[str] = []

    def check(ok: bool, message: str):
        print(("PASS: " if ok else "FAIL: ") + message)
        if not ok:
            failures.append(message)

    for name, digest in REFERENCE["files"].items():
        data = (release / name).read_bytes()
        if sha256(data) != digest:
            print(f"FAIL: {name} is not the Forma v0.14.0 release asset (sha256 {sha256(data)})")
            return 1
    with tarfile.open(release / "echelon-foundry-design-system-0.14.0.tgz") as tgz:
        member = tgz.extractfile(REFERENCE["brandCss"]["tarballMember"])
        reference_css = member.read()
    check(sha256(reference_css) == REFERENCE["brandCss"]["sha256"], "release tarball dist/brands/echelon.css has the recorded sha256")

    # 1. Sources moved unchanged.
    theirs = json.loads((forma / "brands/echelon.brand.json").read_text())
    ours = json.loads((ROOT / "theme/echelon.brand.json").read_text())
    theirs["identity"].pop("assets"), ours["identity"].pop("assets")
    check(with_deviations(theirs) == ours,
          f"theme/echelon.brand.json equals Forma's brands/echelon.brand.json apart from identity.assets and the {len(APPROVED)} owner-approved colour values")
    theirs = json.loads((forma / "themes/echelon/marketing.tokens.json").read_text())
    ours = json.loads((ROOT / "theme/echelon-marketing.tokens.json").read_text())
    theirs.pop("$description"), ours.pop("$description")
    check(with_marketing_deviations(theirs) == ours,
          f"theme/echelon-marketing.tokens.json equals Forma's themes/echelon/marketing.tokens.json apart from $description and the {len(MARKETING['tokenRepoints'])} owner-approved role repoints")
    core = json.loads((forma / "tokens/echelon.tokens.json").read_text())["primitive"]
    carried = json.loads((ROOT / "theme/echelon-primitives.tokens.json").read_text())["primitive"]
    expected_core = with_primitive_deviations(core)
    differing = [f"{g}.{k}" for g, group in carried.items() for k, v in group.items() if expected_core[g].get(k) != v]
    check(not differing,
          f"all {sum(len(g) for g in carried.values())} carried primitive entries equal Forma's tokens/echelon.tokens.json apart from the owner-approved "
          f"{len(MARKETING['primitiveChanges'])} changes and {len(MARKETING['primitiveAdditions'])} additions {differing or ''}")
    rendered = build_theme.render_template((ROOT / "theme/echelon-marketing.template.css").read_text(), "ef", "echelon")
    check(rendered == (forma / "themes/echelon/marketing.css").read_text(),
          "rendered theme/echelon-marketing.template.css is byte-identical to Forma's themes/echelon/marketing.css")

    with tempfile.TemporaryDirectory(prefix="echelon-parity-") as tmp:
        out = pathlib.Path(tmp)
        try:
            build_theme.build(forma, REFERENCE["ref"], REFERENCE["brandAttribute"], out)
        except build_theme.BuildError as error:
            print(f"FAIL: build against Forma {REFERENCE['ref']}: {error}")
            return 1
        built_css = (out / "dist/echelon.css").read_bytes()
        marketing = (out / "dist/echelon-marketing.css").read_text()

        # 2. Brand CSS. Also compile Forma's own manifest with the same staged compiler.
        deltas = approved_css_deltas(reference_css.decode(), built_css.decode())
        check(not deltas,
              f"dist/echelon.css is byte-identical to Forma v0.14.0 release dist/brands/echelon.css apart from approved colour values (sha256 {sha256(built_css)}) {deltas or ''}")
        with tempfile.TemporaryDirectory(prefix="forma-own-") as tmp2:
            work = pathlib.Path(tmp2)
            project, _ = build_theme.stage_compiler(forma, "BrandCompiler", work)
            (work / "in").mkdir()
            (work / "in/echelon.brand.json").write_text(
                json.dumps(with_deviations(json.loads((forma / "brands/echelon.brand.json").read_text())), indent=2) + "\n")
            build_theme.dotnet_run(project, work / "in", work / "out")
            check((work / "out/echelon.css").read_bytes() == built_css,
                  "dist/echelon.css is byte-identical to BrandCompiler output for Forma's own brands/echelon.brand.json plus the approved colour values")

    # 3. Marketing.
    theme_release = (release / "forma-marketing-theme-echelon.css").read_text()
    ours_body, theirs_body = after_header(marketing).split("\n"), after_header(theme_release).split("\n")
    changed = [(a, b) for a, b in zip(theirs_body, ours_body) if a != b]
    deltas = line_deltas(theirs_body, ours_body, comments_ok=True, extra=css_triples(MARKETING_CSS))
    check(not deltas,
          f"dist/echelon-marketing.css body equals forma-marketing-theme-echelon.css except {len(changed)} lines: comments and approved colour values {deltas or ''}")
    for theirs_line, ours_line in changed:
        print(f"      Forma: {theirs_line}\n      theme: {ours_line}")
    neutral = (release / "forma-marketing.css").read_text()
    combined = (release / "forma-echelon-marketing.css").read_text()
    reconstructed = css_only(after_header(neutral)) + css_only(after_header(marketing))
    expected = css_only(combined)
    check(not line_deltas(expected, reconstructed, extra=css_triples(MARKETING_CSS)),
          f"forma-marketing.css + dist/echelon-marketing.css = forma-echelon-marketing.css ({len(expected)} CSS lines, comments and blank lines removed)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
