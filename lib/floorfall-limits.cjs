'use strict';
const LIMITS=Object.freeze({join:120,action:7200,read:1800,ws:30}),WINDOW_MS=60000,MAX_IPS=4096;
// Use the transport address; forwarding headers are not trusted without a configured proxy.
function createIpLimiter(clock=Date.now){
 const clients=new Map();let lastWindow=Math.floor(clock()/WINDOW_MS);
 return (req,kind)=>{
  const window=Math.floor(clock()/WINDOW_MS);
  if(window!==lastWindow){for(const [ip,bucket]of clients)if(bucket.window!==window)clients.delete(ip);lastWindow=window}
  const ip=req.socket?.remoteAddress||'local';let bucket=clients.get(ip);
  if(!bucket){if(clients.size>=MAX_IPS)return false;bucket={window,counts:{}};clients.set(ip,bucket)}
  const count=bucket.counts[kind]||0;if(count>=LIMITS[kind])return false;
  bucket.counts[kind]=count+1;return true;
 };
}
module.exports={createIpLimiter,LIMITS,WINDOW_MS,MAX_IPS};
