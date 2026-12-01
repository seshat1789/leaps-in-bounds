"""Reassemble geometry batches from the public census's filtered parent chunks."""
from hashlib import sha256


def records(path):
    with path.open('rb') as stream:
        while block := stream.read(17 * 65536):
            if len(block) % 17:
                raise ValueError(f'Truncated class stream: {path}')
            for offset in range(0, len(block), 17):
                yield block[offset:offset + 17]


def prepare(catalog, cache, batches, selected=None, materialize=True):
    positive = sorted(catalog.glob('positive-[0-9][0-9][0-9][0-9][0-9][0-9]'))
    negative = sorted(catalog.glob('negative-[0-9][0-9][0-9][0-9][0-9][0-9]'))
    if not positive or not negative:
        raise ValueError('Missing public census positive or negative parent chunks')
    shapes = sorted({key.split('/')[1] for key in batches if selected is None or key == selected})
    for shape in shapes:
        filename = shape + '.bin'
        excluded = set(records(catalog / 'seeds' / filename))
        for folder in negative:
            excluded.update(records(folder / filename))
        rows = (row for folder in positive for row in records(folder / filename) if row not in excluded)
        for key in sorted(k for k in batches if k.endswith('/' + shape)):
            item = batches[key]
            first = item['passes'][0]
            size = first['exact'] + first['unresolved']
            digest = sha256()
            write = materialize and (selected is None or selected == key)
            if write:
                folder = cache / key
                folder.mkdir(parents=True, exist_ok=True)
            output = (folder / 'eligible.bin').open('wb') if write else None
            try:
                for start in range(0, size, 65536):
                    count = min(65536, size - start)
                    block = b''.join(next(rows, b'') for _ in range(count))
                    if len(block) != 17 * count:
                        raise ValueError(f'Too few public census rows for {key}')
                    digest.update(block)
                    if output is not None:
                        output.write(block)
            finally:
                if output is not None:
                    output.close()
            if digest.hexdigest() != item['sourceSHA256']:
                raise ValueError(f'Public census source digest disagrees for {key}')
        if next(rows, None) is not None:
            raise ValueError(f'Extra eligible public census rows for {shape}')
