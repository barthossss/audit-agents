"""Walk the target repository and decide which files each axis agent should read."""
import os
from dataclasses import dataclass
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "vendor", "dist", "build", ".next", ".nuxt", "out", "coverage",
             "__pycache__", ".venv", "venv", "env", ".idea", ".vscode", "target", ".gradle", ".opencode", ".claude"}
SKIP_FILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "Cargo.lock", "composer.lock",
              "opencode.json"}

MARKUP = {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".astro", ".php", ".twig", ".ejs", ".hbs",
          ".erb", ".njk", ".liquid", ".cshtml", ".razor"}
STYLE = {".css", ".scss", ".sass", ".less"}
SCRIPT = {".js", ".mjs", ".cjs", ".ts"}
BACKEND = {".py", ".rb", ".go", ".java", ".kt", ".cs", ".rs", ".c", ".cpp", ".h", ".sh", ".pl", ".scala", ".swift"}
CONFIG = {".json", ".yml", ".yaml", ".toml", ".ini", ".cfg", ".conf", ".xml", ".properties", ".tf", ".env"}
CONFIG_NAMES = {"Dockerfile", "docker-compose.yml", "docker-compose.yaml", "requirements.txt", "Gemfile",
                "go.mod", "pom.xml", "build.gradle", "Pipfile", "nginx.conf", ".htaccess", "Procfile"}
MEDIA = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tif", ".tiff", ".webp", ".avif", ".svg", ".ico",
         ".mp4", ".webm", ".mov", ".avi", ".mp3", ".wav", ".ogg", ".woff", ".woff2", ".ttf", ".otf", ".eot", ".pdf"}

MAX_TEXT_BYTES = 400_000  # bigger text files (minified bundles, dumps) are listed but not read


@dataclass
class FileInfo:
    rel: str
    size: int
    ext: str
    is_text: bool

    @property
    def name(self):
        return os.path.basename(self.rel)


def is_env_file(name: str) -> bool:
    return name == ".env" or (name.startswith(".env.") and not name.endswith((".example", ".sample", ".template")))


def scan(root: Path) -> list[FileInfo]:
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for fn in sorted(filenames):
            if fn in SKIP_FILES:
                continue
            p = Path(dirpath) / fn
            if p.is_symlink() or not p.is_file():
                continue
            size = p.stat().st_size
            ext = p.suffix.lower() if not fn.startswith(".env") else ".env"
            is_text = False
            if ext not in MEDIA and size <= MAX_TEXT_BYTES:
                try:
                    with p.open("rb") as stream:
                        chunk = stream.read(4096)
                    is_text = b"\x00" not in chunk
                    chunk.decode("utf-8")
                except (UnicodeDecodeError, OSError):
                    is_text = False
            files.append(FileInfo(str(p.relative_to(root)), size, ext, is_text))
    return files


def files_for_axis(axis: str, files: list[FileInfo]) -> list[FileInfo]:
    def wanted(f: FileInfo) -> bool:
        if not f.is_text:
            return False
        if f.name.endswith((".min.js", ".min.css", ".map")):
            return False
        if axis == "accessibility":
            return f.ext in MARKUP | STYLE
        if axis == "security":
            return (f.ext in SCRIPT | BACKEND | CONFIG | MARKUP or f.name in CONFIG_NAMES
                    or is_env_file(f.name)) and f.ext not in STYLE
        if axis == "greenit":
            return f.ext in MARKUP | STYLE | SCRIPT | BACKEND or f.name in {"package.json", "requirements.txt"}
        raise ValueError(axis)
    return [f for f in files if wanted(f)]


def batches(files: list[FileInfo], budget_kb: int) -> list[list[FileInfo]]:
    """Group files (kept in directory order) into batches that fit the model's context."""
    out, cur, cur_size = [], [], 0
    for f in files:
        if cur and cur_size + f.size > budget_kb * 1024:
            out.append(cur)
            cur, cur_size = [], 0
        cur.append(f)
        cur_size += f.size
    if cur:
        out.append(cur)
    return out


def heavy_assets(files: list[FileInfo], min_kb: int = 100) -> list[FileInfo]:
    return sorted((f for f in files if f.ext in MEDIA and f.size >= min_kb * 1024), key=lambda f: -f.size)


def human(n: int) -> str:
    for unit in ("o", "Ko", "Mo", "Go"):
        if n < 1024:
            return f"{n:.0f} {unit}"
        n /= 1024
    return f"{n:.1f} To"
