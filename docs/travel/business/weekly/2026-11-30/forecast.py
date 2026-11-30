import json,sys
from pathlib import Path
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('forecast.json')
d=json.loads(p.read_text());i=d['inputs'];o=d['outputs']
def mul(*v):return None if any(x is None for x in v) else __import__('math').prod(v)
o['views']=mul(d['videos'],i['views_per_video']);o['clicks']=mul(o['views'],i['outbound_click_rate'])
o['recorded_bookings']=mul(o['clicks'],i['booking_conversion_rate']);o['completed_bookings']=mul(o['recorded_bookings'],i['completion_rate'])
o['earned']=mul(o['completed_bookings'],i['average_booking_value'],i['commission_rate'])
o['net']=None if o['earned'] is None or i['costs'] is None else o['earned']-i['costs']
o['paid']=None
print(json.dumps(d,indent=2))
