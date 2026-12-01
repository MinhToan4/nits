"""OpenCV clip viewer and append-only coach annotation tool."""
import argparse
import csv
from pathlib import Path

try:
    from .validate_labels import ROOT, SCHEMA, load_schema, read_labels, validate_labels, validate_rows
except ImportError:
    from validate_labels import ROOT, SCHEMA, load_schema, read_labels, validate_labels, validate_rows


def choose_label(schema, action):
    verdicts = schema['verdicts']
    for index, verdict in enumerate(verdicts, 1):
        print(f'{index}: {verdict}')
    choice = int(input('Verdict number: '))
    if not 1 <= choice <= len(verdicts):
        raise ValueError('Invalid verdict choice')
    verdict = verdicts[choice - 1]
    selected = []
    if verdict == 'incorrect':
        codes = list(schema['actions'][action])
        for index, code in enumerate(codes, 1):
            print(f'{index}: {code} {schema["actions"][action][code]}')
        choices = [int(x.strip()) for x in input('Error numbers, comma separated: ').split(',')]
        if any(not 1 <= x <= len(codes) for x in choices):
            raise ValueError('Invalid error choice')
        selected = sorted({codes[x - 1] for x in choices})
    confidence = input('Confidence [0..1]: ').strip()
    notes = input('Notes: ')
    return dict(verdict=verdict, error_codes=';'.join(selected), confidence=confidence, notes=notes)


def annotate(path, args, schema, existing, cv2):
    parts = path.stem.split('_')
    if len(parts) != 6:
        print(f'Skip invalid filename: {path.name}; expected S001_E2_side_20261109_correct_T01.mp4')
        return True
    subject, action, view = parts[:3]
    if action not in schema['actions'] or view not in schema['views']:
        print(f'Skip unknown action/view: {path.name}')
        return True
    cap = cv2.VideoCapture(str(path))
    try:
        fps = cap.get(cv2.CAP_PROP_FPS)
        count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if not cap.isOpened() or not (0 < fps < float('inf')) or count < 1:
            print(f'Cannot read video metadata: {path}')
            return True
        position, start, end = 0, 0, count
        playing = False
        label = None
        while True:
            cap.set(cv2.CAP_PROP_POS_FRAMES, position)
            ok, frame = cap.read()
            if not ok:
                print(f'Cannot decode frame {position}: {path.name}')
                return True
            # Keep the viewer usable on laptop screens without altering source data.
            scale = min(1, 1100 / frame.shape[1], 700 / frame.shape[0])
            if scale < 1:
                frame = cv2.resize(frame, None, fx=scale, fy=scale)
            lines = [path.stem, f'{position/fps:.3f}s | [{start/fps:.3f}, {end/fps:.3f}) | {label or "no label"}',
                     'Space play | a/d frame | j/l second | s/e bounds | m menu | w save | n next | q quit']
            for i, line in enumerate(lines):
                cv2.putText(frame, line, (10, 24 + i * 24), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)
            cv2.imshow('Label clips', frame)
            key = cv2.waitKey(max(1, round(1000 / fps)) if playing else 30) & 0xff
            if key == ord('q') or cv2.getWindowProperty('Label clips', cv2.WND_PROP_VISIBLE) < 1:
                return False
            if key == ord('n'):
                return True
            if key == ord(' '):
                playing = not playing
            elif key in map(ord, 'adjl'):
                playing = False
                delta = {ord('a'): -1, ord('d'): 1, ord('j'): -round(fps), ord('l'): round(fps)}[key]
                position = max(0, min(count - 1, position + delta))
            elif key == ord('s'):
                start = position
            elif key == ord('e'):
                end = position + 1
            elif key == ord('m'):
                playing = False
                try:
                    label = choose_label(schema, action)
                except (ValueError, EOFError) as exc:
                    print(f'Menu cancelled: {exc}')
            elif key == ord('w'):
                playing = False
                if label is None:
                    print('Choose label with m first')
                    continue
                row = dict(clip_id=path.stem, subject_id=subject, action_code=action, view=view,
                           fps=str(fps), start_s=f'{start/fps:.9f}', end_s=f'{end/fps:.9f}',
                           coach_id=args.coach, **label)
                errors = validate_rows(existing + [row], schema)
                if errors:
                    print('\n'.join(errors))
                    continue
                args.csv.parent.mkdir(parents=True, exist_ok=True)
                header = not args.csv.exists() or args.csv.stat().st_size == 0
                with args.csv.open('a', newline='', encoding='utf-8') as stream:
                    writer = csv.DictWriter(stream, fieldnames=schema['columns'])
                    if header:
                        writer.writeheader()
                    writer.writerow(row)
                    stream.flush()
                existing.append(row)
                print(f'Saved {path.stem} [{row["start_s"]}, {row["end_s"]})')
            if playing:
                if position == count - 1:
                    playing = False
                else:
                    position += 1
    finally:
        cap.release()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--clips', type=Path, required=True)
    parser.add_argument('--csv', type=Path, default=ROOT / 'data/labels.csv')
    parser.add_argument('--coach', required=True)
    parser.add_argument('--schema', type=Path, default=SCHEMA)
    parser.add_argument('--include-labelled', action='store_true')
    args = parser.parse_args()
    if not args.coach.strip():
        parser.error('--coach cannot be blank')
    try:
        schema = load_schema(args.schema)
        existing = []
        if args.csv.exists() and args.csv.stat().st_size:
            errors = validate_labels(args.csv, args.schema)
            if errors:
                raise ValueError('\n'.join(errors))
            _, existing = read_labels(args.csv)
        clips = sorted(p for p in args.clips.rglob('*') if p.suffix.lower() in {'.mp4', '.mov', '.avi', '.mkv'})
        if not clips:
            raise ValueError(f'No videos in {args.clips}')
        if len({p.stem for p in clips}) != len(clips):
            raise ValueError('Duplicate clip_id filenames; rename before labelling')
        import cv2
        done = {r['clip_id'] for r in existing if r['coach_id'] == args.coach}
        try:
            for path in clips:
                if path.stem in done and not args.include_labelled:
                    continue
                if not annotate(path, args, schema, existing, cv2):
                    break
        finally:
            cv2.destroyAllWindows()
    except (OSError, ValueError, ImportError) as exc:
        parser.exit(1, f'{exc}\n')


if __name__ == '__main__':
    main()
