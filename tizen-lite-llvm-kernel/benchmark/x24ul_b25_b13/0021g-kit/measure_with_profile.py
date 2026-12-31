"""Run the same v7.5 collector through the separately pinned .25 profile."""
import measure
from x24ul_board_profile import install

if __name__ == '__main__':
    install(measure.kit.u7)
    measure.main()
