from tempfile import TemporaryDirectory
from handover_fixture import reconnect
from incident import inspect


def main():
    inspect()
    for stage in ('half', 'settled'):
        with TemporaryDirectory() as directory:
            reading = reconnect(directory, stage)
        issued, card_revision, accepted, old, new, handed = reading['before']
        print(f'paused old={old} accepted={accepted} new={new} compacted={issued} card={card_revision} isolated={handed}')
        print(f"stop={stage} reopened={reading['revision']} signed-route={reading['online']} picked-route={reading['picked']}")
        print(f"continued={reading['continued']} cold-online={reading['again']} cold-card={reading['again_card']}")


if __name__ == '__main__':
    main()
