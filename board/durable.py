import os


def sync_file(stream):
    stream.flush()
    os.fsync(stream.fileno())


def install(staged, destination):
    os.replace(staged, destination)
    sync_directory(destination.parent)


def sync_directory(path):
    descriptor = os.open(path, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
