from .durable import install, sync_directory, sync_file
from .framing import frame, read_frame
from .records import decode, encode


class Journal:
    def __init__(self, directory):
        self.path = directory / 'batch.wal'
        if not self.path.exists():
            with self.path.open('xb') as stream:
                sync_file(stream)
            sync_directory(directory)

    def recover(self):
        batches = []
        with self.path.open('r+b') as stream:
            while True:
                start = stream.tell()
                data = read_frame(stream, allow_tail=True)
                if data is None:
                    if stream.tell() != start:
                        stream.truncate(start)
                        sync_file(stream)
                    return batches
                batches.append(decode(data))

    def append(self, revision, rows):
        with self.path.open('ab') as stream:
            stream.write(frame(encode(revision, rows)))
            sync_file(stream)

    def retire(self, through):
        staged = self.path.with_suffix('.next')
        with self.path.open('rb') as old, staged.open('wb') as new:
            while True:
                data = read_frame(old)
                if data is None:
                    break
                if decode(data)[0] > through:
                    new.write(frame(data))
            sync_file(new)
        install(staged, self.path)
