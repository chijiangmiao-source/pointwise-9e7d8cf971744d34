import json
import sys
from .reader import Reader


def main():
    request = json.load(sys.stdin)
    card = bytes.fromhex(request['card'])
    reader = Reader(card)
    answers = [reader.route(*query) for query in request['queries']]
    json.dump({'revision': reader.revision, 'bytes': len(card), 'routes': answers}, sys.stdout)


if __name__ == '__main__':
    main()
