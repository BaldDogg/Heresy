// Browser-native duel. No third-party scripts. The room code stays on device.
(() => {
  const box = document.getElementById('room');
  const area = document.getElementById('roomActions');
  const msg = document.getElementById('roomState');
  const names = ['Шай-Хулуд', 'Император', 'Хорус', 'Кёрз', 'Лоргар', 'Лев', 'Сангвиний', 'Феррус Манус', 'Фулгрим', 'Леман Русс', 'Магнус', 'Рогал Дорн', 'Пертурабо', 'Джагатай', 'Мортарион', 'Вулкан', 'Коракс', 'Ангрон', 'Жиллиман', 'Альфарий', 'Лето II'];
  // Each player may lead by 45 frames. A full history spans both leads,
  // including a short switch between the direct and the backup connection.
  const MAX_LEAD = 45, HISTORY = 96;
  const enc = new TextEncoder(), dec = new TextDecoder();
  const random = n => crypto.getRandomValues(new Uint8Array(n));
  const hex = a => Array.from(a, n => n.toString(16).padStart(2,'0')).join('');
  const word = s => {
    const bytes = enc.encode(s);
    return [bytes.length >> 8, bytes.length & 255, ...bytes];
  };

  // MQTT 3.1.1 subset. Clean session, one exact subscription, no retained data.
  function broker(url, login, name, topic, dest, ready, receive, lost) {
    const ws = new WebSocket(url, 'mqtt');
    ws.binaryType = 'arraybuffer';
    let buffer = new Uint8Array(), active = false;
    function write(type, body) {
      if (ws.readyState !== 1 || ws.bufferedAmount > 64000) return;
      const bytes = [type];
      let len = body.length;
      do {
        const part = len & 127;
        len >>>= 7;
        bytes.push(len ? part | 128 : part);
      } while (len);
      ws.send(Uint8Array.from([...bytes, ...body]));
    }
    const ping = setInterval(() => { if (active) write(192,[]); }, 20000);
    const link = {
      close() { clearInterval(ping); ws.onclose = null; ws.close(); },
      send(data) { write(48,[...word(dest), ...data]); }
    };
    ws.onopen = () => write(16,[...word('MQTT'),4,login ? 194 : 2,0,60,
      ...word(name), ...(login ? [...word('public'),...word('public')] : [])]);
    ws.onclose = () => {clearInterval(ping); lost(link);};
    ws.onmessage = ({data}) => {
      if (!(data instanceof ArrayBuffer) || data.byteLength + buffer.length > 65536) return ws.close();
      const combined = new Uint8Array(buffer.length + data.byteLength);
      combined.set(buffer); combined.set(new Uint8Array(data), buffer.length);
      buffer = combined;
      while (buffer.length > 1) {
        const type = buffer[0];
        let pos = 1, len = 0, digit;
        do {
          if (pos > 3) return ws.close();
          if (pos >= buffer.length) return;
          digit = buffer[pos++];
          len += ((digit & 127) << (7 * (pos - 2)));
        } while (digit & 128);
        if (len > 32768) return ws.close();
        if (buffer.length < pos + len) return;
        const body = buffer.subarray(pos,pos + len);
        buffer = buffer.slice(pos + len);
        if (type === 32) {
          if (body[1] !== 0) return ws.close();
          write(130,[0,1,...word(topic),0]);
        } else if (type === 144) {
          if (body[2] !== 0) return ws.close();
          active = true;
          ready(link);
        } else if (type === 48 && active) {
          const end = 2 + body[0] * 256 + body[1];
          if (dec.decode(body.subarray(2,end)) === topic) receive(link,body.slice(end));
        }
      }
    };
    return link;
  }

  // Distinct topic and AES key material. The short invitation is for friends only.
  async function roomKeys(code) {
    const raw = await crypto.subtle.importKey('raw', enc.encode(code), 'PBKDF2',false,['deriveBits']);
    const bits = new Uint8Array(await crypto.subtle.deriveBits({
      name:'PBKDF2',salt:enc.encode('heresy-duel-v6'),iterations:180000,hash:'SHA-256'
    },raw,384));
    const key = await crypto.subtle.importKey('raw',bits.slice(16),'AES-GCM',false,['encrypt','decrypt']);
    return {prefix:'heresy5/'+hex(bits.slice(0,16))+'/',key};
  }
  async function seal(key, value) {
    const iv = random(12);
    const data = await crypto.subtle.encrypt({name:'AES-GCM',iv},key,enc.encode(JSON.stringify(value)));
    return new Uint8Array([...iv,...new Uint8Array(data)]);
  }
  async function unseal(key, bytes) {
    const clear = await crypto.subtle.decrypt({name:'AES-GCM',iv:bytes.slice(0,12)},key,bytes.slice(12));
    return JSON.parse(dec.decode(clear));
  }

  let current, setup = 0, choice;
  function stop() {
    const old = current;
    current = null;
    if (old) old.close();
    delete box.dataset.transport;
  }
  function view(message) {
    area.replaceChildren();
    msg.textContent = message;
  }
  function add(tag, text) {
    const n = document.createElement(tag);
    n.textContent = text;
    area.append(n);
    return n;
  }
  function button(label, fn) {
    const b = add('button',label);
    b.type = 'button';
    b.onclick = fn;
    return b;
  }
  function back() {
    stop();
    setup = -1;
    box.hidden = true;
    document.getElementById('canvas').focus();
  }
  function fail(reason) {
    stop();
    setup = 0;
    box.hidden = false;
    view(reason);
    button('К комнатам', lobby);
    button('В меню выбора', back);
  }
  function lobby() {
    stop();
    setup = 0;
    box.hidden = false;
    view('Твой боец — ' + names[choice] + '. Создай комнату или введи код друга.');
    button('Создать комнату', () => connect(true));
    const input = add('input','');
    input.type='text'; input.placeholder = '8 цифр';
    input.setAttribute('aria-label','Код комнаты');
    input.maxLength = 12; input.inputMode = 'numeric'; input.autocomplete='off';
    input.oninput = () => {input.value = input.value.replace(/[^0-9]/g,'').slice(0,8);};
    const join = () => {
      if (!/^[0-9]{8}$/.test(input.value)) {
        msg.textContent = 'Код комнаты состоит из восьми цифр.';
        input.focus();
      } else connect(false, input.value);
    };
    input.onkeydown = e => { if (e.key==='Enter') join(); };
    button('Войти',join);
    button('Назад',back);
  }
  function connect(host, code) {
    stop();
    if (!window.crypto?.subtle) return fail('Открой игру по HTTPS для подключения к комнате.');
    if (host) code = String(crypto.getRandomValues(new Uint32Array(1))[0] % 100000000).padStart(8,'0');
    view(host ? 'Открываем комнату…' : 'Ищем комнату друга…');
    button('Отмена', lobby);
    const session = current = new Duel(host,code);
    session.open().catch(() => {
      if (current === session) fail('Не удалось открыть комнату. Проверь подключение к сети.');
    });
  }

  class Duel {
    constructor(host, code) {
      this.host = host;
      this.code = code;
      this.id = hex(random(12));
      this.other = null;
      this.links = new Set();
      this.ready = new Set();
      this.first = host ? choice : null;
      this.second = null;
      this.joined = false;
      this.pendingICE = [];
      this.signals = Promise.resolve();
      this.sent = 0;
      this.received = 0;
      this.local = [];
      this.remote = [];
      this.history = [];
      this.lastSend = this.lastDirect = this.lastHello = 0;
      this.deadline = performance.now() + 45000;
    }

    async open() {
      const {prefix,key} = await roomKeys(this.code);
      if (this !== current) return;
      this.key = key;
      const incoming = prefix + (this.host ? 'h' : 'g');
      const outgoing = prefix + (this.host ? 'g' : 'h');
      if (window.BroadcastChannel) {
        const bus = new BroadcastChannel(prefix);
        this.tab = {send: data => bus.postMessage(data), close: () => bus.close()};
        bus.onmessage = e => this.receive(this.tab,e.data);
        this.links.add(this.tab);
        this.ready.add(this.tab);
        if (!this.host) this.publish('hello',null,this.tab);
      }
      this.clock = setInterval(() => this.tick(),100);
      this.connectTimer = setTimeout(() => {
        if (this !== current || this.other) return;
        for (const [url,login] of [
          ['wss://broker.emqx.io:8084/mqtt',false],
          ['wss://public.cloud.shiftr.io/mqtt',true]
        ]) {
          try {
            const link = broker(url,login,'h'+hex(random(10)),incoming,outgoing,
              l => this.available(l), (l,d) => this.receive(l,d), l => this.lost(l));
            this.links.add(link);
          } catch { /* The other endpoint may be reachable. */ }
        }
      }, this.host ? 0 : 300);
    }

    available(link) {
      if (this !== current || !this.links.has(link)) return;
      this.ready.add(link);
      if (!this.host) return this.publish('hello',null,link);
      if (this.advertised) return;
      this.advertised = true;
      this.deadline = performance.now()+600000;
      view('Передай код другу. Ждём второго игрока…');
      add('strong',this.code);
      button('Скопировать код',async e => {
        const el = e.currentTarget;
        try {await navigator.clipboard.writeText(this.code);el.textContent='Скопировано';}
        catch {el.textContent='Выдели код мышью';}
      });
      button('Отмена',lobby);
    }

    lost(link) {
      this.links.delete(link);
      this.ready.delete(link);
      if (this !== current) return;
      if (link === this.route && !this.direct()) {
        fail('Связь с комнатой потеряна. Создайте новую комнату.');
      } else if (!this.other && this.links.size === (this.tab ? 1 : 0)) {
        fail('Оба сервера комнат недоступны. Проверь сеть или открой игру через другую сеть.');
      }
    }

    async publish(type, value, target = this.route) {
      if (!target || !this.ready.has(target)) return;
      const packet = [this.id, this.other, type, value];
      try {
        const bytes = await seal(this.key,packet);
        if (this === current || type === 'bye') target.send(bytes);
      } catch { /* Retry from the periodic handshake or input window. */ }
    }

    async receive(link, bytes) {
      if (this !== current || !this.ready.has(link) || !(bytes instanceof Uint8Array) ||
          bytes.length < 28 || bytes.length > 24576) return;
      let packet;
      try {packet = await unseal(this.key,bytes);} catch {return;}
      if (this !== current || !this.ready.has(link) || !Array.isArray(packet)) return;
      const [from,to,type,value] = packet;
      if (!/^[0-9a-f]{24}$/.test(from) || from === this.id) return;
      const hello = type === 'hello' && this.host && to === null;
      if (!hello && to !== this.id) return;
      if (!this.other) {
        if (!hello && (this.host || type !== 'welcome' || !this.fighter(value))) return;
        this.route = link;
        this.other = from;
        this.deadline = performance.now() + 120000;
        for (const l of this.links) {
          if (l === link) continue;
          l.close(); this.links.delete(l); this.ready.delete(l);
        }
        if (this.host) {
          view('Друг подключился и выбирает бойца. Твой боец — ' + names[this.first] + '.');
          button('Выйти',back);
          this.publish('welcome',this.first);
        } else {
          this.first = value;
          view('Соперник — '+names[value]+'. Выбери своего бойца.');
          names.forEach((name,i) => {
            if (i !== value) button(name,() => {
              this.second = i;
              view('Соперник найден. Начинаем бой…');
              button('Выйти',back);
              this.publish('pick',i);
            });
          });
          button('Выйти',back);
          this.publish('ready',null);
        }
        this.transport();
        return;
      }
      if (from !== this.other || link !== this.route) return;
      if (type === 'bye') return fail('Соперник вышел из комнаты.');
      if (type === 'frames') {
        this.accept(value);
        return;
      }
      if (hello) return this.publish('welcome',this.first);
      if (type === 'welcome' && !this.host) return this.publish('ready',null);
      if (this.host && (type === 'ready' || type === 'pick')) {
        this.confirmed = true;
        if (!this.tried) this.negotiate();
        if (type === 'pick' && this.fighter(value) && value !== this.first) {
          if (this.second === null) this.second = value;
          this.publish('start',this.second);
          this.start();
        }
      } else if (!this.host && type === 'start' && value === this.second && this.fighter(value)) {
        this.start();
      } else if (type === 'rtc') {
        this.signals = this.signals.then(() => this.signal(value)).catch(() => this.disableRTC());
      }
    }

    fighter(n) {return Number.isInteger(n) && n >= 0 && n < names.length;}
    direct() {return this.dc?.readyState === 'open';}
    transport() {
      if (this !== current) return;
      const label = this.direct() ? 'WebRTC' : this.route === this.tab ? 'Вкладки' : 'Ретранслятор';
      box.dataset.transport = label;
      if (!box.hidden) {
        let line = area.querySelector('small');
        if (!line) line = add('small','');
        line.style.flexBasis = '100%';
        line.textContent = 'Связь · ' + label;
      }
    }

    // One offerer. Trickle candidates can arrive before SDP via the room.
    createRTC() {
      const pc = this.pc = new RTCPeerConnection({iceServers:[
        {urls:'stun:stun.cloudflare.com:3478'}, {urls:'stun:stun.l.google.com:19302'}
      ]});
      pc.onicecandidate = ({candidate}) => {
        if (candidate && this.pc === pc) this.publish('rtc',{ice:candidate.toJSON?.() ?? candidate});
      };
      pc.onconnectionstatechange = () => {
        if (pc === this.pc && pc.connectionState === 'failed') this.disableRTC();
      };
      if (!this.host) pc.ondatachannel = e => this.attach(e.channel);
      return pc;
    }
    async negotiate() {
      this.tried = true;
      try {
        const pc = this.createRTC();
        this.attach(pc.createDataChannel('duel-v6',{ordered:true}));
        const offer = await pc.createOffer();
        await pc.setLocalDescription(offer);
        this.publish('rtc',{sdp:offer.sdp});
      } catch {this.disableRTC();}
    }
    async signal(data) {
      if (this !== current || this.disabled || !data) return;
      if (data.ice) {
        if (this.pc?.remoteDescription) await this.pc.addIceCandidate(data.ice).catch(() => {});
        else if (this.pendingICE.length < 64) this.pendingICE.push(data.ice);
        return;
      }
      if (typeof data.sdp !== 'string' || this.pc?.remoteDescription) return;
      const pc = this.pc || this.createRTC();
      await pc.setRemoteDescription({type:this.host ? 'answer' : 'offer',sdp:data.sdp});
      for (const ice of this.pendingICE.splice(0)) await pc.addIceCandidate(ice).catch(() => {});
      if (!this.host) {
        const answer = await pc.createAnswer();
        await pc.setLocalDescription(answer);
        this.publish('rtc',{sdp:answer.sdp});
      }
    }
    attach(dc) {
      if (this.dc || dc.label !== 'duel-v6' || this !== current) return dc.close();
      this.dc = dc;
      dc.onopen = () => {this.lastDirect = performance.now(); this.transport();};
      dc.onmessage = ({data}) => {
        if (this !== current || dc !== this.dc || typeof data !== 'string' || data.length > 1024) return;
        if (data === 'bye') return fail('Соперник вышел из комнаты.');
        try {this.accept(JSON.parse(data));} catch {return;}
        this.lastDirect = performance.now();
      };
      dc.onerror = dc.onclose = () => {if (dc === this.dc) this.disableRTC();};
      if (this.direct()) dc.onopen();
    }
    disableRTC() {
      const pc = this.pc;
      this.disabled = true;
      this.pc = this.dc = null;
      pc?.close();
      this.transport();
    }
    start() {
      if (this.joined) return;
      this.joined = true;
      this.startedAt = this.last = performance.now();
      setup = (this.host ? 10000 : 20000) + this.first*100 + this.second;
      box.hidden = true;
      document.getElementById('canvas').focus();
    }
    tick() {
      if (this !== current) return;
      const now = performance.now();
      if (!this.joined) {
        if (now > this.deadline) {
          if (this.other) return fail('Время выбора бойца истекло.');
          if (this.advertised) return fail('Время ожидания истекло. Создай комнату заново.');
          return fail(this.ready.size > (this.tab ? 1 : 0)
            ? 'Комната не найдена. Проверь код и обнови игру у обоих игроков.'
            : 'Нет связи с серверами комнат. Проверь подключение к сети.');
        }
        if (now - this.lastHello < 1400) return;
        this.lastHello = now;
        if (!this.host && !this.other) {
          for (const link of this.ready) this.publish('hello',null,link);
        } else if (this.host && this.other && !this.confirmed) this.publish('welcome',this.first);
        else if (!this.host && this.second !== null) this.publish('pick',this.second);
        return;
      }
      if (this.direct() && now - Math.max(this.lastDirect,this.startedAt) > 1800) this.disableRTC();
      if (!this.direct() && this.sent && now - this.lastSend > 190) this.flush();
    }
    // Cumulative, numbered inputs survive lost batches and route changes.
    // The engine can display a prediction while waiting for these confirmations.
    accept(data) {
      if (!this.joined || !Array.isArray(data)) return;
      const [end,masks,ack] = data;
      if (!Number.isSafeInteger(end) || end <= this.received || end > this.received + HISTORY ||
          !Array.isArray(masks) || masks.length > HISTORY || masks.length < end-this.received ||
          masks.some(x => !Number.isInteger(x) || x < 0 || x > 2047)) return;
      if (this.remote.length + end - this.received > 100) return fail('Ошибка синхронизации матча.');
      if (Number.isSafeInteger(ack) && ack > (this.acked || 0) && ack <= this.sent) this.acked = ack;
      this.remote.push(...masks.slice(this.received-end));
      this.received = end;
      this.last = performance.now();
    }
    flush() {
      this.lastSend = performance.now();
      // Only resupply unacknowledged inputs, with a small overlap for jitter.
      const count = Math.max(4,this.sent - (this.acked || 0) + 2);
      const packet = [this.sent,this.history.slice(-count),this.received];
      if (this.direct()) {
        try {
          if (this.dc.bufferedAmount < 8192) return this.dc.send(JSON.stringify(packet));
        } catch { /* Continue from the same frame through the backup route. */ }
        this.disableRTC();
      }
      this.publish('frames',packet);
    }
    step(mask) {
      // A negative mask only drains already matched input. Never sample an
      // extra action on a frame replayed by the Python simulation.
      if (mask >= 0) {
        const now = performance.now();
        if (now - this.last > 20000 && !this.remote.length) {
          fail('Соперник перестал отвечать. Создайте комнату заново.');
          return -1;
        }
        if (this.local.length >= MAX_LEAD && !this.remote.length) return 0;
        const changed = mask !== this.history.at(-1);
        this.local.push(mask);
        this.history.push(mask);
        if (this.history.length > HISTORY) this.history.shift();
        this.sent++;
        // Relay key transitions immediately, batch unchanged holds. A direct
        // channel sends every tick. Limit queued traffic on slow connections.
        if (this.direct() || this.route === this.tab || this.sent === 1 ||
            now-this.lastSend >= (changed ? 12 : 65)) this.flush();
      }
      if (!this.remote.length || !this.local.length) return 1;
      const mine = this.local.shift(), other = this.remote.shift();
      const more = this.local.length && this.remote.length ? (1 << 23) : 0;
      // If the other simulation is already several ticks ahead even after
      // transit, consume one extra tick per six updates until clocks converge.
      const catchUp = this.remote.length > 2 && !this.local.length && this.sent % 6 === 0;
      return (catchUp ? 1 << 24 : 0) + more + 2 + (this.host ? mine+2048*other : other+2048*mine);
    }
    close() {
      clearTimeout(this.connectTimer);
      clearInterval(this.clock);
      if (this.direct()) {try {this.dc.send('bye');} catch {}}
      this.disableRTC();
      const cleanup = () => {for (const link of this.links) link.close();};
      if (this.other) this.publish('bye',null).finally(cleanup);
      else cleanup();
    }
  }

  window.heresyLobby = n => {choice=n;lobby();};
  window.heresyPoll = () => setup;
  window.heresyLeave = back;
  window.heresyStep = mask => current?.joined ? current.step(mask) : -1;
  // Report actual canvas presents, not requestAnimationFrame callbacks.
  let stats;
  window.heresyFPS = fps => {
    if (!stats || stats.hidden) return;
    const link = current?.joined
      ? ' · ' + box.dataset.transport + ' · Кадров без ответа — ' + current.local.length
      : '';
    stats.textContent = fps + ' FPS' + link;
  };
  window.addEventListener('keydown', e => {
    if (e.code !== 'F3' || !box.hidden) return;
    e.preventDefault();
    if (e.repeat) return;
    if (!stats) {
      stats = document.createElement('output');
      stats.id = 'performance';
      stats.textContent = 'Измеряем частоту кадров…';
      document.body.append(stats);
    } else stats.hidden = !stats.hidden;
  },true);
  window.addEventListener('pagehide',stop);
  // Keep the room field usable if SDL restores focus to the game canvas.
  window.addEventListener('paste', e => {
    if (box.hidden) return;
    const field = area.querySelector('input');
    const digits = e.clipboardData?.getData('text/plain').replace(/[^0-9]/g, '');
    if (field && digits?.length === 8) {
      field.value = digits;
      field.focus();
      e.preventDefault();
      e.stopImmediatePropagation();
    }
  },true);
  for(const key of ['keydown','keyup','keypress']){
    window.addEventListener(key, e=>{
      if(box.hidden)return;
      if(e.key==='Escape'){if(key==='keydown')back();e.preventDefault();}
      else if (key==='keydown' && !e.metaKey && !e.ctrlKey && !e.altKey) {
        const field=area.querySelector('input');
        if (field && (e.key==='Enter' || /^\d$/.test(e.key) || e.key==='Backspace')) {
          e.preventDefault();
          field.focus();
          if (e.key==='Enter') field.onkeydown(e);
          else {
            const start=field.selectionStart, end=field.selectionEnd;
            const remove=e.key==='Backspace';
            if (remove || field.value.length<8 || end>start) {
              field.setRangeText(remove ? '' : e.key,
                remove && start===end ? Math.max(0,start-1) : start, end, 'end');
            }
          }
        }
      }
      e.stopImmediatePropagation();
    },true);
  }
})();
