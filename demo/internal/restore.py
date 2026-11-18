"""Stream the evaluated dump without prior runtime requests/results into a private DB."""
import gzip
import sys
skip = False
with gzip.open(sys.argv[1], 'rt') as source:
    for line in source:
        if skip:
            if line.rstrip('\n') == r'\.':
                skip = False
            continue
        if line.startswith('COPY run.'):
            skip = True
            continue
        sys.stdout.write(line)
