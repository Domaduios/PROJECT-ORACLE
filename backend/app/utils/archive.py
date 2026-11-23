"""
Safe archive extraction.

Defends against: path traversal (../, absolute paths, drive letters),
symlinks, zip bombs (total uncompressed size, file count, compression ratio),
and oversized individual files.
"""
import stat
import zipfile
from pathlib import Path, PurePosixPath


class UnsafeArchiveError(ValueError):
    pass


MAX_FILES = 5000
MAX_TOTAL_UNCOMPRESSED = 200 * 1024 * 1024  # 200 MB
MAX_SINGLE_FILE = 20 * 1024 * 1024  # 20 MB
MAX_RATIO = 100  # uncompressed / compressed

SKIP_DIRS = {"node_modules", ".git", "__pycache__", ".venv", "venv", "dist", "build", ".next"}


def _is_safe_member(name: str) -> bool:
    if not name or "\x00" in name:
        return False
    if name.startswith(("/", "\\")) or (len(name) > 1 and name[1] == ":"):
        return False
    parts = PurePosixPath(name.replace("\\", "/")).parts
    return ".." not in parts


def safe_extract_zip(zip_path: Path, dest: Path) -> dict:
    """Extract zip_path into dest safely. Returns stats. Raises UnsafeArchiveError."""
    dest = dest.resolve()
    dest.mkdir(parents=True, exist_ok=True)
    try:
        zf = zipfile.ZipFile(zip_path)
    except zipfile.BadZipFile as e:
        raise UnsafeArchiveError("File is not a valid ZIP archive") from e

    with zf:
        infos = zf.infolist()
        if len(infos) > MAX_FILES:
            raise UnsafeArchiveError(f"Archive has too many entries (>{MAX_FILES})")
        total = 0
        for info in infos:
            if not _is_safe_member(info.filename):
                raise UnsafeArchiveError(f"Unsafe path in archive: {info.filename!r}")
            mode = (info.external_attr >> 16) & 0xFFFF
            if stat.S_ISLNK(mode):
                raise UnsafeArchiveError(f"Symlinks are not allowed: {info.filename!r}")
            if info.file_size > MAX_SINGLE_FILE:
                raise UnsafeArchiveError(f"File too large in archive: {info.filename!r}")
            if info.compress_size and info.file_size / max(info.compress_size, 1) > MAX_RATIO and info.file_size > 1024 * 1024:
                raise UnsafeArchiveError("Suspicious compression ratio (possible zip bomb)")
            total += info.file_size
            if total > MAX_TOTAL_UNCOMPRESSED:
                raise UnsafeArchiveError("Archive uncompressed size exceeds limit")

        # Check if all files are inside a single root directory
        all_parts = [PurePosixPath(info.filename.replace("\\", "/")).parts for info in infos if info.filename]
        common_root = None
        if all_parts and all(len(parts) > 0 for parts in all_parts):
            # Check if all entries start with the same directory
            first_part = all_parts[0][0]
            single_file = any(len(p) == 1 and not i.is_dir() for p, i in zip(all_parts, [x for x in infos if x.filename]))
            is_package = any(p[1:] == ("__init__.py",) for p in all_parts)
            if all(parts[0] == first_part for parts in all_parts) and not single_file and not is_package:
                # All files share one wrapper folder (e.g. repo-main/) - strip it
                common_root = first_part

        extracted = 0
        skipped = 0
        for info in infos:
            parts = PurePosixPath(info.filename.replace("\\", "/")).parts
            if any(p in SKIP_DIRS for p in parts):
                skipped += 1
                continue

            # Strip common root if present
            if common_root and parts and parts[0] == common_root:
                parts = parts[1:]  # Remove the common root directory

            # Skip if nothing left after stripping root
            if not parts:
                continue

            target = (dest / Path(*parts)).resolve()
            if dest not in target.parents and target != dest:
                raise UnsafeArchiveError(f"Path escapes destination: {info.filename!r}")
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            # Stream with a hard cap in case headers lie about size.
            written = 0
            with zf.open(info) as src, open(target, "wb") as out:
                while chunk := src.read(65536):
                    written += len(chunk)
                    if written > MAX_SINGLE_FILE:
                        raise UnsafeArchiveError("File exceeded declared size during extraction")
                    out.write(chunk)
            extracted += 1
    return {"files_extracted": extracted, "files_skipped": skipped, "uncompressed_bytes": total}
