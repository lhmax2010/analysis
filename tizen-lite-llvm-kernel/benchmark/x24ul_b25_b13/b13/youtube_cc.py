"""Run the shared YouTube automation with board 13's CC test video."""

from pathlib import Path
import sys
import types


SERIAL = '192.168.108.13:26101'
VIDEO_ID = '3KQk8a8DCAY'
TITLE = '2 Hours 4K Forest Stream Relaxing River Sounds - Nature Sounds, Singing Birds Ambience, River'
TOOLS = Path(__file__).resolve().parents[2] / 'youtube_tools'


def use_cc_report(original_video_id):
    # The shared renderer embeds the old clip, quality label and USB profile.
    # Adapt those literals in memory and leave its data parsing and calculations intact.
    source = TOOLS / 'report.py'
    contents = source.read_text()
    for old, new in (
        (original_video_id, VIDEO_ID),
        ('COSTA RICA IN 4K 60fps HDR', TITLE),
        ('2160p60 HDR', '2160p60'),
        ('确认无 U 盘', '确认 Kingston 0951:177f 仍直连原 USB 口'),
    ):
        if old not in contents:
            raise RuntimeError(f'Shared report template no longer contains {old!r}')
        contents = contents.replace(old, new)
    module = types.ModuleType('report')
    module.__file__ = str(source)
    exec(compile(contents, source, 'exec'), vars(module))
    sys.modules['report'] = module


def main():
    if sys.argv[1:3] != ['--serial', SERIAL] or '--serial' in sys.argv[3:]:
        raise SystemExit(f'Usage: {Path(__file__).name} --serial {SERIAL} ACTION [ARGS]')
    sys.path.insert(0, str(TOOLS))
    import youtube

    if sys.argv[3:] == ['report']:
        use_cc_report(youtube.VIDEO_ID)
    youtube.VIDEO_ID = VIDEO_ID
    youtube.DEEP_LINK = f'app_launcher -s {youtube.APP} PAYLOAD "#play?v={VIDEO_ID}"'
    youtube.main()


if __name__ == '__main__':
    main()
