// Run with Node 22+. No network. Optional RTC=1 uses a local werift data channel.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync(__dirname + '/room.js','utf8');
const delay = ms => new Promise(resolve => setTimeout(resolve,ms));
const sockets = new Set();
let dropped = false, channel;

// In-memory MQTT transport: split CONNACK, echo subscriptions and route QoS 0.
class Socket {
  constructor(url) {
    this.url = url;
    this.readyState = 1;
    this.bufferedAmount = 0;
    sockets.add(this);
    setImmediate(() => this.onopen?.());
  }
  close() {this.readyState = 3; sockets.delete(this);}
  deliver(bytes, ms=0) {
    const data = Uint8Array.from(bytes).buffer;
    setTimeout(() => {if (this.readyState === 1) this.onmessage({data});},ms);
  }
  send(packet) {
    let pos = 1;
    while (packet[pos++] & 128) {}
    const topic = i => Buffer.from(packet.slice(i+2,i+2+packet[i]*256+packet[i+1])).toString();
    if (packet[0] === 16) {
      this.deliver([32]); this.deliver([2,0,0]);
    } else if (packet[0] === 130) {
      this.topic = topic(pos+2);
      this.deliver([144,3,0,1,0]);
    } else if (packet[0] === 48) {
      for (const other of sockets) {
        if (other.url !== this.url || other.topic !== topic(pos)) continue;
        if (dropped && ++this.n % 4 === 1) continue;
        other.deliver(packet, dropped && this.n % 3 === 1 ? 120 : 0);
        if (dropped) other.deliver(packet,200);
      }
    }
  }
  n = 0;
}
let RTC;
if (process.env.RTC) {
  const {RTCPeerConnection} = require('werift');
  RTC = class extends RTCPeerConnection {
    constructor() {super({iceServers:[],iceAdditionalHostAddresses:['127.0.0.1'],iceUseIpv6:false});}
    createDataChannel(...args) {return channel = super.createDataChannel(...args);}
  };
}
function player() {
  const nodes = {};
  function element(tag) {
    return {tag,children:[],style:{},dataset:{},append(n){this.children.push(n);},
      replaceChildren(){this.children=[];},focus(){},setAttribute(){},querySelector(){return null;}};
  }
  const doc = {getElementById(k){return nodes[k] ??= element(k);},createElement:element};
  const w = {document:doc,crypto,TextEncoder,TextDecoder,Uint8Array,ArrayBuffer,
    addEventListener(){},setTimeout,clearTimeout,setInterval,clearInterval,performance,
    WebSocket:Socket,RTCPeerConnection:RTC};
  w.window=w;
  vm.runInNewContext(source,w);
  w.get = t => nodes.roomActions.children.find(k=>k.textContent===t || k.tag===t);
  w.route = () => nodes.room.dataset.transport;
  return w;
}
async function wait(test) {
  for (let n=0;n<800;n++) {if (test()) return; await delay(25);}
  throw Error('Timed out waiting for '+test);
}
async function run() {
  const a = player(), b = player();
  a.heresyLobby(19); b.heresyLobby(0);
  a.get('Создать комнату').onclick();
  await wait(()=>a.get('strong'));
  const code = a.get('strong').textContent;
  assert.match(code,/^\d{8}$/);
  b.get('input').value = code;
  b.get('Войти').onclick();
  await wait(()=>b.get('Магнус'));
  assert.ok(!b.get('Альфарий'));
  b.get('Магнус').onclick();
  await wait(()=>a.heresyPoll() === 11910 && b.heresyPoll() === 21910);
  if (RTC) await wait(()=>a.route() === 'WebRTC' && b.route() === 'WebRTC');
  console.log('Connected:',a.route(),b.route());
  const left=[],right=[];
  let i=0,j=0;
  for (let t=0;t<400;t++) {
    if (t===140) {if (channel) channel.close(); dropped = true;}
    const x = a.heresyStep(i%11), y = b.heresyStep(j%13);
    assert.ok(x>=0 && y>=0);
    if (x) i++; if (y) j++;
    for (const [peer,first,out] of [[a,x,left],[b,y,right]]) {
      let data=first;
      while (data>=2) {
        out.push(data & ((1<<23)-1));
        if (!(data & (1<<23))) break;
        data=peer.heresyStep(-1);
      }
    }
    await delay(12);
  }
  const n = Math.min(left.length,right.length);
  assert.ok(n>300);
  for (let k=0;k<n;k++) {
    assert.equal(left[k],right[k]);
    assert.equal(left[k],2 + k%11 + (k%13)*2048);
  }
  assert.equal(a.route(),'Ретранслятор');
  console.log('Matched',n,'frames, including lost, duplicated and reordered batches.');
  dropped=false;
  a.heresyLeave();
  await wait(()=>b.heresyPoll()===0);
  await wait(()=>sockets.size===0);
  console.log('Disconnect OK');
}
run().then(()=>process.exit(0),e=>{console.error(e);process.exit(1);});
