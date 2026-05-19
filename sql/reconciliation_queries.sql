select
  p.position_id,
  p.security_id,
  p.quantity,
  p.market_value,
  px.close_price,
  abs(p.market_value - (p.quantity * px.close_price)) as break_amount
from positions p
left join prices px on px.security_id = p.security_id;
