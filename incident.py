from tempfile import TemporaryDirectory
from board.station import Station
from field_fixture import offsite, shift


def inspect():
    with TemporaryDirectory() as directory:
        station = Station(directory)
        station.accept(shift())
        station.compact()
        card = station.issue()
    answer = offsite(card, [(1, 2, None), (1, 2, 20)])
    normal, isolated = answer['routes']
    print(f"card version={answer['revision']} bytes={answer['bytes']} normal={normal}")
    print(f'isolated=20 route={isolated}')
    return normal, isolated


def main():
    normal, isolated = inspect()
    if normal in ([20], [21]) and isolated is None:
        print('FIELD_OPEN_WITH_21_CONNECTED')
        return 1
    if normal not in ([20], [21]) or isolated != [21]:
        raise AssertionError((normal, isolated))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
