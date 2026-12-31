"""Run the v7.6 observation wrapper around the pinned v2.1.1-llvm kit."""
from importlib.util import module_from_spec, spec_from_file_location
import sys

sys.path.append('.0021g')
from v76_rules import audit_catalog, capture_media

source=spec_from_file_location('measure_v75','.0021g/measure.py')
previous=module_from_spec(source)
source.loader.exec_module(previous)
base_g=previous.health_g
base_review=previous.kit.u7.review_only


def g(run):
    base_g(run)
    from tv_state import SOURCE_READ, PLAYER_LOG
    capture_media(run,previous.one,SOURCE_READ,PLAYER_LOG)
    audit_catalog(run,previous.one)


def review_only(run, issue):
    return issue in getattr(run,'v76_allowed_issues',()) or base_review(run,issue)


if __name__=='__main__':
    if sys.argv[sys.argv.index('--serial')+1]=='192.168.108.25:26101':
        from x24ul_board_profile import install
        install(previous.kit.u7)
    previous.health_g=g
    previous.kit.u7.review_only=review_only
    previous.main()
