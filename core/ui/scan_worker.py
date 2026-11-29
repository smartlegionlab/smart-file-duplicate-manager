# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
import os
import hashlib
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from PyQt5.QtCore import QThread, pyqtSignal

class ScanWorker(QThread):
    progress_updated = pyqtSignal(int, int, str)
    scan_finished = pyqtSignal(dict, float)
    scan_error = pyqtSignal(str)

    def __init__(self, root_path, dupes_folder, min_size, max_size,
                 include_ext, exclude_ext, threads,
                 exclude_paths="", include_hidden=False,
                 sample_chunk=0, sample_threshold=104857600):
        super().__init__()
        self.root_path = root_path
        self.dupes_folder = dupes_folder.rstrip('/\\') + os.sep
        self.dupes_base = os.path.normpath(dupes_folder)
        self.min_size = min_size
        self.max_size = max_size
        self.threads = threads or (os.cpu_count() or 4)
        self.is_running = True
        self.last_update_time = time.time()
        self.include_ext_set = self._parse_list(include_ext)
        self.exclude_ext_set = self._parse_list(exclude_ext)
        self.exclude_paths = tuple(p.strip() for p in exclude_paths.split(',') if p.strip()) if exclude_paths else ()
        self.include_hidden = include_hidden
        self.sample_chunk = sample_chunk
        self.sample_threshold = sample_threshold
        self.prefix_bytes = 4096

    @staticmethod
    def _parse_list(value):
        if not value or not value.strip():
            return None
        return set(e.strip().lower() for e in value.split(',') if e.strip())

    def stop(self):
        self.is_running = False

    def _should_skip_dir(self, path):
        if not self.include_hidden:
            if os.path.basename(path).startswith('.'):
                return True
        norm = os.path.normpath(path)
        if norm == self.dupes_base or norm.startswith(self.dupes_base + os.sep):
            return True
        if self.exclude_paths:
            if any(p in norm for p in self.exclude_paths):
                return True
        return False

    def _walk_files(self):
        stack = [self.root_path]
        root_norm = os.path.normpath(self.root_path)
        while stack:
            if not self.is_running:
                return
            current = stack.pop()
            if os.path.normpath(current) != root_norm and self._should_skip_dir(current):
                continue
            try:
                with os.scandir(current) as it:
                    dirs = []
                    for entry in it:
                        if not self.is_running:
                            return
                        if entry.is_dir(follow_symlinks=False):
                            dirs.append(entry.path)
                            continue
                        if not entry.is_file(follow_symlinks=False):
                            continue
                        name = entry.name
                        if not self.include_hidden and name.startswith('.'):
                            continue
                        ext = os.path.splitext(name)[1].lower()
                        if self.include_ext_set and ext not in self.include_ext_set:
                            continue
                        if self.exclude_ext_set and ext in self.exclude_ext_set:
                            continue
                        try:
                            st = entry.stat(follow_symlinks=False)
                        except OSError:
                            continue
                        size = st.st_size
                        if size < self.min_size or size > self.max_size or size == 0:
                            continue
                        yield (entry.path, size, st.st_mtime)
                    for d in dirs:
                        stack.append(d)
            except OSError:
                continue

    def _prefix_hash(self, path, size):
        try:
            with open(path, 'rb') as f:
                data = f.read(min(self.prefix_bytes, size))
            return hashlib.md5(data).hexdigest()
        except OSError:
            return None

    def _sample_chunks(self, size, chunk):
        yield (0, min(chunk, size))
        if size > chunk:
            middle = (size - chunk) // 2
            yield (middle, min(chunk, size - middle))
        if size > 2 * chunk:
            end = size - chunk
            yield (end, min(chunk, size - end))

    def _full_hash(self, path, size):
        try:
            import xxhash
            hasher = xxhash.xxh64()
            xx = True
        except ImportError:
            hasher = hashlib.md5()
            xx = False
        try:
            if self.sample_chunk > 0 and size >= self.sample_threshold:
                chunk = min(self.sample_chunk, size)
                with open(path, 'rb') as f:
                    for offset, length in self._sample_chunks(size, chunk):
                        if not self.is_running:
                            return None
                        f.seek(offset)
                        remaining = length
                        while remaining > 0:
                            if not self.is_running:
                                return None
                            buf = f.read(min(1024 * 1024, remaining))
                            if not buf:
                                break
                            hasher.update(buf)
                            remaining -= len(buf)
            else:
                with open(path, 'rb') as f:
                    for buf in iter(lambda: f.read(1024 * 1024), b''):
                        if not self.is_running:
                            return None
                        hasher.update(buf)
            if xx:
                return f"{hasher.intdigest():016x}"
            return hasher.hexdigest()
        except OSError:
            return None

    def _compare_chunk(self, a, b, offset, length):
        try:
            with open(a, 'rb') as fa, open(b, 'rb') as fb:
                fa.seek(offset)
                fb.seek(offset)
                remaining = length
                while remaining > 0:
                    ba = fa.read(min(1024 * 1024, remaining))
                    bb = fb.read(min(1024 * 1024, remaining))
                    if ba != bb:
                        return False
                    if not ba:
                        break
                    remaining -= len(ba)
            return True
        except OSError:
            return False

    def _files_identical(self, a, b, size):
        if size > 0 and self.sample_chunk > 0 and size >= self.sample_threshold:
            chunk = min(self.sample_chunk, size)
            for offset, length in self._sample_chunks(size, chunk):
                if not self._compare_chunk(a, b, offset, length):
                    return False
            return True
        try:
            with open(a, 'rb') as fa, open(b, 'rb') as fb:
                while True:
                    ba = fa.read(1024 * 1024)
                    bb = fb.read(1024 * 1024)
                    if ba != bb:
                        return False
                    if not ba:
                        return True
        except OSError:
            return False

    def _confirm_group(self, group, size):
        ref_path = group[0][0]
        out = [group[0]]
        for item in group[1:]:
            if self._files_identical(ref_path, item[0], size):
                out.append(item)
        return out

    def run(self):
        start_time = time.time()
        try:
            files = []
            total_found = 0
            self.last_update_time = time.time()
            self.progress_updated.emit(0, 0, "Scanning directory structure...")
            for path, size, mtime in self._walk_files():
                if not self.is_running:
                    return
                files.append((path, size, mtime))
                total_found += 1
                now = time.time()
                if total_found % 200 == 0 or now - self.last_update_time > 0.2:
                    self.progress_updated.emit(total_found, 0, f"Scanning... {total_found} files found")
                    self.last_update_time = now
            if not self.is_running:
                return
            self.progress_updated.emit(total_found, total_found, f"Scan complete. Found {total_found} files")
            by_size = {}
            for path, size, mtime in files:
                by_size.setdefault(size, []).append((path, size, mtime))
            candidates = [lst for lst in by_size.values() if len(lst) > 1]
            if not candidates:
                self.scan_finished.emit({}, time.time() - start_time)
                return
            prefix_jobs = []
            for lst in candidates:
                for path, size, mtime in lst:
                    prefix_jobs.append((size, path, mtime))
            self.progress_updated.emit(0, len(prefix_jobs), f"Prefix hashing {len(prefix_jobs)} candidates (4KB each)...")
            prefix_buckets = {}
            processed = 0
            self.last_update_time = time.time()
            with ThreadPoolExecutor(max_workers=self.threads) as executor:
                futures = {executor.submit(self._prefix_hash, path, size): (size, path, mtime)
                           for size, path, mtime in prefix_jobs}
                for future in as_completed(futures):
                    if not self.is_running:
                        executor.shutdown(wait=False, cancel_futures=True)
                        return
                    size, path, mtime = futures[future]
                    ph = future.result()
                    if ph:
                        prefix_buckets.setdefault((size, ph), []).append((path, size, mtime))
                    processed += 1
                    now = time.time()
                    if processed % 50 == 0 or now - self.last_update_time > 0.1:
                        self.progress_updated.emit(processed, len(prefix_jobs),
                                                   f"Prefix hashing: {processed}/{len(prefix_jobs)}")
                        self.last_update_time = now
            full_jobs = []
            for (size, ph), lst in prefix_buckets.items():
                if len(lst) > 1:
                    for path, _, mtime in lst:
                        full_jobs.append((size, path, mtime))
            if not full_jobs:
                self.scan_finished.emit({}, time.time() - start_time)
                return
            self.progress_updated.emit(0, len(full_jobs), f"Full hashing {len(full_jobs)} real candidates...")
            full_results = []
            processed = 0
            self.last_update_time = time.time()
            with ThreadPoolExecutor(max_workers=self.threads) as executor:
                futures = {executor.submit(self._full_hash, path, size): (size, path, mtime)
                           for size, path, mtime in full_jobs}
                for future in as_completed(futures):
                    if not self.is_running:
                        executor.shutdown(wait=False, cancel_futures=True)
                        return
                    size, path, mtime = futures[future]
                    fh = future.result()
                    if fh:
                        full_results.append((size, path, mtime, fh))
                    processed += 1
                    now = time.time()
                    if processed % 10 == 0 or now - self.last_update_time > 0.1:
                        self.progress_updated.emit(processed, len(full_jobs), f"Full hashing: {processed}/{len(full_jobs)}")
                        self.last_update_time = now
            buckets = {}
            for size, path, mtime, fh in full_results:
                buckets.setdefault((size, fh), []).append((path, size, mtime))
            final_results = {}
            for (size, fh), lst in buckets.items():
                if len(lst) < 2:
                    continue
                confirmed = self._confirm_group(lst, size)
                if len(confirmed) >= 2:
                    final_results.setdefault(fh, []).extend(confirmed)
            if self.is_running:
                self.scan_finished.emit(final_results, time.time() - start_time)
        except Exception as e:
            self.scan_error.emit(str(e))
