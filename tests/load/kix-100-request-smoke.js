import http from 'k6/http';
import { check, sleep } from 'k6';
const base=(__ENV.KIX_BASE_URL||'https://kix-store.iq').replace(/\/$/,'');
export const options={scenarios:{smoke:{executor:'shared-iterations',vus:20,iterations:100,maxDuration:'90s'}},thresholds:{http_req_failed:['rate<0.02'],http_req_duration:['p(95)<2500']}};
export default function(){const url=(__VU+__ITER)%2===0?base+'/owner.html':base+'/';const r=http.get(url,{redirects:3});check(r,{'status 2xx':x=>x.status>=200&&x.status<300,'HTML response':x=>(x.headers['Content-Type']||'').includes('text/html')});sleep(.15)}