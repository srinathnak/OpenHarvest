globalThis.OpenHarvestSamples = {
  "prices": "country,market_id,commodity_id,date,currency,price,unit,price_type,price_flag,source\nIND,IN001,rice,2026-12-10,INR,2400,100 kg,wholesale,observed,synthetic-demo\nKEN,KE001,maize,2026-12-09,KES,4500,90 kg,wholesale,observed,synthetic-demo\nBRA,BR001,maize,2026-12-08,BRL,72,60 kg,wholesale,observed,synthetic-demo\nUSA,US001,wheat,2026-12-11,USD,6,bushel,wholesale,observed,synthetic-demo\nFRA,FR001,wheat,2026-10-01,EUR,210,t,wholesale,observed,synthetic-demo\nMEX,MX001,maize,2026-12-10,MXN,0,kg,retail,observed,synthetic-demo\n",
  "before": "row_id,market_code,external_id,lot\nr1,001234,123456789012345678,MARCH3\nr2,000042,123456789012345679,2E3\n",
  "after": "row_id,market_code,external_id,lot\nr2,42,123456789012345000,2000\nr1,1234,123456789012345000,3-Mar\n"
};
