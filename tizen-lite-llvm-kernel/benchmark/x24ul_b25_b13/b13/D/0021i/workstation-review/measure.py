"""v7.7 read-only reporting around the pinned kit and .25 profile."""
import sys

sys.path.append('.0021g')
sys.path.append('.0021h')
import measure_base as base
from media_cpu import window
from v76_rules import audit_catalog, capture_media, export, read

prior_g=base.health_g
prior_review=base.kit.u7.review_only


def g(run):
    prior_g(run)
    readings={}
    for stage in ('B','E'):
        a,z=[read(run.out/f'{stage}-P2-{suffix}.txt') for suffix in ('t0','t1')]
        try:
            results=window(a,z)
            if results['boot_id']!=run.boot:
                raise ValueError('P2 boot changed')
            readings[stage]=results
        except (KeyError,ValueError) as exc:
            readings[stage]=dict(unverified=str(exc))
    export(run.out/'G-v77-media-cpu.json',readings)
    from tv_state import SOURCE_READ, PLAYER_LOG
    capture_media(run,base.one,SOURCE_READ,PLAYER_LOG)
    audit_catalog(run,base.one)
    if any(item.get('confirmed_above_10') for item in readings.values()):
        raise RuntimeError('v7.7 media-server exceeded 10% of one core')
    if any(item.get('one_core_pct') is None for item in readings.values()):
        raise RuntimeError('v7.7 media-server P2 CPU unverified')


def review_only(run, issue):
    return issue in getattr(run,'v76_allowed_issues',()) or prior_review(run,issue)


if __name__=='__main__':
    if sys.argv[sys.argv.index('--serial')+1]=='192.168.108.25:26101':
        from x24ul_board_profile import install
        install(base.kit.u7)
    base.health_g=g
    base.kit.u7.review_only=review_only
    base.main()
