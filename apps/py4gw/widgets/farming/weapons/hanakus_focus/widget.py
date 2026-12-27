"""Farm the Hanaku's Focus."""

from py4gw.widgets.farming._shared.multibox_farm import Leg
from py4gw.widgets.farming._shared.multibox_farm import MultiboxFarm

ROUTE = [
    (-7080.29, -21352.27),
    (-6318.91, -20829.62),
]

farm = MultiboxFarm(
    "Hanaku's Focus Farm",
    outpost=289,
    legs=[
        Leg(exit=[(-11133.13, -18248.88)], map_id=202, path=ROUTE),
    ],
    icon="apps/py4gw/widgets/farming/weapons/hanakus_focus/icon.png",
)
main = farm.main
