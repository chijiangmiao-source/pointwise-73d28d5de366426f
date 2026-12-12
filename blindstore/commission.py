import os
import tempfile
from pathlib import Path
from .layout import CAPACITY, IMAGE, KEYS, PAGE
from .media import open_image, sync_directory
from .transfer import write_exact
from .waveform import freeze


def initialize(directory, waves):
    root = Path(directory)
    root.mkdir(parents=True, exist_ok=True)
    target = root / IMAGE
    if target.exists():
        os.close(open_image(root))
        return
    with tempfile.NamedTemporaryFile(dir=root) as staging:
        fd = staging.fileno()
        os.ftruncate(fd, CAPACITY)
        count = 0
        for key, wave in enumerate(waves):
            if key >= KEYS:
                raise ValueError('初装样位过多')
            write_exact(fd, key * PAGE, freeze(wave), None)
            count += 1
        if count != KEYS:
            raise ValueError('初装样位不足')
        os.fsync(fd)
        try:
            os.link(staging.name, target)
        except FileExistsError:
            os.close(open_image(root))
    sync_directory(root)
