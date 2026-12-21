"""Witness Mini 3D points at its own repository, never at the original."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_the_app_points_at_witness_mini_3d_not_the_original():
    """The fork stands on its own: its links, update check and package
    pages name its repository, not Serpentine3D's site or releases. (The
    credit in About still links to Serpentine3D, by design.)"""
    fork = "github.com/exmachina100/Witness-Serpentine3D"
    for name in ("pyproject.toml", "serpentine3d/launcher.py",
                 "serpentine3d/ui/welcome.py", "serpentine3d/media/endcard.py",
                 "serpentine3d/utils/updates.py"):
        text = (ROOT / name).read_text(encoding="utf-8")
        assert "chisomobanzi.github.io" not in text, name
        assert "serpentine3d.com" not in text, name
        assert "chisomobanzi/Serpentine3D" not in text, name
        assert fork in text or fork.split("/", 1)[1] in text, name


def test_the_docs_and_site_point_at_witness_mini_3d_not_the_original():
    """The pages people read and the docs build say the same: no links to
    the original's repository, site, analytics or donation page."""
    names = ["mkdocs.yml", "CONTRIBUTING.md", "README.md",
             "website/index.html", "ROADMAP.md"]
    names += [str(p.relative_to(ROOT)) for p in (ROOT / "docs").rglob("*")
              if p.suffix in (".md", ".html")]
    for name in names:
        text = (ROOT / name).read_text(encoding="utf-8")
        for gone in ("chisomobanzi", "serpentine3d.com", "goatcounter",
                     "ko-fi.com"):
            assert gone not in text, (name, gone)
