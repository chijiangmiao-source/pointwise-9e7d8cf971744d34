def between(root, steps, start, end):
    stops = [root] + [stop for _, stop in steps]
    if start not in stops or end not in stops:
        return None
    first = stops.index(start)
    last = stops.index(end)
    if first <= last:
        return steps[first:last]
    return [(steps[index][0], stops[index]) for index in range(first - 1, last - 1, -1)]


def line_sequence(start, section):
    stops = [start]
    numbers = []
    for number, stop in section:
        if stop in stops:
            index = stops.index(stop)
            del stops[index + 1:]
            del numbers[index:]
        else:
            stops.append(stop)
            numbers.append(number)
    return numbers
