from os import environ, listdir


def reordered_fields(line):
    """Read fields by key when the record uses a different order."""
    for field in line[1:-1].split(b","):
        if field[1] == 109:  # ms
            milliseconds = int(field[5:])
        elif field[2] == 101:  # service
            service = field[11:-1]
        else:
            error = field[10] == 101  # status begins with e for err
    return service, error, milliseconds


def crunch(source, target):
    totals = {}
    lookup = totals.get

    while lines := source.read(262144):
        # Finish the last record before splitting this block.
        if lines[-1] != 10:
            lines += source.readline()
        for line in lines.splitlines():
            if line[3] == 101 and line[-2] != 34:
                # Service comes first and ms is the only unquoted value.
                # The final colon therefore belongs to ms, even in names with ':'.
                colon = line.rindex(b":")
                error = line[colon - 9] == 101
                service = line[12:colon - 20 - error]
                milliseconds = int(line[colon + 1:-1])
            else:
                service, error, milliseconds = reordered_fields(line)

            stats = lookup(service)
            if stats is None:
                totals[service] = [1, int(error), milliseconds, milliseconds]
            else:
                stats[0] += 1
                stats[1] += error
                stats[2] += milliseconds
                if milliseconds > stats[3]:
                    stats[3] = milliseconds

    write = target.write
    for service in sorted(totals):
        count, errors, sum_ms, max_ms = totals[service]
        write(b"%s,%d,%d,%d,%d\n" % (service, count, errors, sum_ms, max_ms))


def main():
    input_dir = environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    filename, = listdir(input_dir)
    with open(f"{input_dir}/{filename}", "rb") as source:
        with open(f"{output_dir}/{filename[:-3]}.out", "wb") as target:
            crunch(source, target)


if __name__ == "__main__":
    main()
