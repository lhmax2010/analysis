"""Use the pinned kit's existing X24UL profile on X24UL board .25."""
import re

SERIAL = '192.168.108.25:26101'


def install(collector):
    validate_board = collector.FixedStateRun.validate_board

    def validate_x24ul_board(run, detail):
        if run.args.serial not in (SERIAL, '192.168.108.26:26101'):
            return validate_board(run, detail)

        # This is the X24UL branch used by the pinned kit on .13.
        run.kantsu2e = 'kantsu2e' in detail.lower()
        if not re.search(r'MemTotal:\s+[1-9]\d* kB', detail):
            raise RuntimeError('platform MemTotal unavailable')

    collector.FixedStateRun.validate_board = validate_x24ul_board


if __name__ == '__main__':
    import collect_u11

    install(collect_u11.u7)
    collect_u11.main()
