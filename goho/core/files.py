# Reading text files and listing folders.

import os


class FileUtils:
    SKIP_DIRS = {".git", ".svn", ".hg", "__pycache__", "node_modules", ".venv", "venv", ".idea", ".vs"}
    BINARY_EXTS = {
        "png", "jpg", "jpeg", "gif", "bmp", "ico", "webp", "mp3", "mp4", "m4a", "mp4a", "wav", "avi", "mkv",
        "mov", "zip", "rar", "7z", "gz", "tar", "exe", "dll", "so", "bin", "pdf", "doc", "docx", "xls",
        "xlsx", "ppt", "pptx", "class", "jar", "pyc", "ttf", "otf", "woff", "woff2",
    }

    @staticmethod
    def read_text(path):
        with open(path, "r", encoding="utf-8-sig", errors="strict") as f:
            return f.read()

    @classmethod
    def is_binary(cls, path):
        # True for binary files (images, video, zip...). They can't be previewed but are still sent byte for byte.
        if os.path.splitext(path)[1].lower().lstrip(".") in cls.BINARY_EXTS:
            return True
        try:
            with open(path, "rb") as f:
                chunk = f.read(4096)
        except OSError:
            return True
        if b"\0" in chunk:
            return True
        try:
            chunk.decode("utf-8")
        except UnicodeDecodeError as e:
            # Error in the middle, not just a multi-byte character cut at the end
            return e.start < len(chunk) - 4
        return False

    @staticmethod
    def parse_ext_filter(text):
        return {e.strip().lower().lstrip(".") for e in text.split(",") if e.strip()}

    @staticmethod
    def name_filter(text):
        # File filter from a string such as "py, .yaml, Jenkinsfile, *config*" (case-insensitive).
        # An entry matches the extension, OR the whole file name, OR a pattern with * ?.
        # Returns a function file_name -> bool (empty string = accept everything).
        import fnmatch
        tokens = [t.strip().lower() for t in text.replace(";", ",").split(",") if t.strip()]
        if not tokens:
            return lambda name: True

        def match(name):
            low = name.lower()
            ext = os.path.splitext(low)[1].lstrip(".")
            for t in tokens:
                if any(c in t for c in "*?["):
                    if fnmatch.fnmatchcase(low, t):
                        return True
                elif low == t or (ext and ext == t.lstrip(".")):
                    return True
            return False
        return match

    @classmethod
    def list_dir(cls, dirpath):
        # Returns sorted (subfolders, files), skipping hidden and junk folders.
        try:
            entries = sorted(os.scandir(dirpath), key=lambda e: e.name.lower())
        except OSError:
            return [], []
        dirs = [e for e in entries if e.is_dir() and e.name not in cls.SKIP_DIRS and not e.name.startswith(".")]
        files = [e for e in entries if e.is_file()]
        return dirs, files
