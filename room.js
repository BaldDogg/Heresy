// The signalling library is only requested after the player asks to host or join.
(() => {
  const box = document.getElementById('room');
  const area = document.getElementById('roomActions');
  const msg = document.getElementById('roomState');
  const names = ['Шай-Хулуд', 'Император', 'Хорус'];
  const prefix = 'heresy-arena-v2-';
  let peer, channel, epoch = 0, choice, host, setup, joined, timeout, next, queue, sent, received, last;
  let lib, bus, timer;
  function library() {
    if (window.Peer) return Promise.resolve();
    if (!lib) lib = new Promise((ok, fail) => {
      const tag = document.createElement('script');
      tag.src = 'https://cdn.jsdelivr.net/npm/peerjs@1.5.5/dist/peerjs.min.js';
      tag.crossOrigin = 'anonymous';
      tag.integrity = 'sha384-x0YgkOr/3UOZP2CRDxGW9e0Q+2Qjyr3uJrm4xU32Y7ZCNAo7Cc7bjhrZMi/dwczu';
      tag.onload = ok;
      tag.onerror = () => {lib = null; fail();};
      document.head.appendChild(tag);
    });
    return lib;
  }
  function stop() {
    ++epoch;
    clearTimeout(timeout);
    if(channel) channel.close();
    if(peer) peer.destroy();
    clearTimeout(timer);
    if(bus) bus.close();
    bus = null;
    peer = channel = null;
    joined = false;
    queue = []; next = []; sent = received = 0;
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
  function start(a,b) {
    clearTimeout(timeout);
    setup = (host ? 100 : 200) + a*10 + b;
    joined = true; last = performance.now();
    box.hidden = true;
    document.getElementById('canvas').focus();
  }
  function localChannel(code,id,guestID) {
    if(!window.BroadcastChannel || new URLSearchParams(location.search).has("webrtc")) return false;
    bus=new BroadcastChannel(prefix+code);
    const handlers = {};
    const local={
      open:true,
      on:(event,fn)=>{handlers[event]=fn;},
      send:data=>bus.postMessage({kind:'message',guestID,data}),
      close:()=>{local.open=false;bus.postMessage({kind:'bye',guestID});}
    };
    bus.onmessage=({data})=>{
      if(id!==epoch || !data || (channel && channel!==local))return;
      if(host && data.kind==='knock' && !channel) {
        guestID=data.guestID;
        bus.postMessage({kind:'welcome',guestID});
        attach(local,id); handlers.open();
      } else if(data.guestID===guestID) {
        if(!host && data.kind==='welcome' && !channel){
          attach(local,id); handlers.open();
        } else if(channel===local && data.kind==='message') handlers.data(data.data);
        else if(channel===local && data.kind==='bye') handlers.close();
      }
    };
    return true;
  }
  function attach(c, id) {
    if (channel || id!==epoch) {c.close(); return;}
    channel = c;
    clearTimeout(timeout);
    timeout = setTimeout(()=>fail('Нет прямой связи. Попробуйте другую сеть.'), 35000);
    c.on('open', () => {
      if(id!==epoch) return;
      clearTimeout(timeout);
      timeout = setTimeout(()=>fail('Время выбора бойца истекло.'), 120000);
      if (host) {
        view('Друг подключился и выбирает бойца. Твой боец — ' + names[choice] + '.');
        button('Выйти',back);
        c.send('pick'+choice);
      }
    });
    c.on('data', data => {
      if(id!==epoch) return;
      if(joined) {
        if(!Number.isSafeInteger(data) || data < 0 || data > 2047 || queue.length >= 100) {
          fail('Ошибка синхронизации матча.'); return;
        }
        queue.push(data); last=performance.now();
      } else if(!host && /^pick[012]$/.test(data)) {
        const first=Number(data[4]);
        view('Соперник — '+names[first]+'. Выбери своего бойца, чтобы начать.');
        names.forEach((name, i) => {
          if(i!==first) button(name, () => { c.send('go'+i);start(first,i); });
        });
        button('Выйти',back);
      } else if(host && /^go[012]$/.test(data) && Number(data[2])!==choice) {
        start(choice,Number(data[2]));
      } else fail('Версии игры не совпадают. Обновите страницу.');
    });
    const lost = () => {if(id===epoch)fail('Соперник вышел или связь прервалась.');};
    c.on('error',lost);
    c.on('close',lost);
  }
  async function connect(create, code) {
    stop(); host=create;
    const id=epoch;
    view('Устанавливаем соединение…');
    button('Отмена', lobby);
    timeout=setTimeout(()=>fail('Не удалось подключиться. Проверьте сеть и код комнаты.'),35000);
    try {
      await library();
      if(id!==epoch) return;
      if(host) code=String(crypto.getRandomValues(new Uint32Array(1))[0]%100000000).padStart(8,'0');
      const guestID = 'heresy-guest-' + crypto.getRandomValues(new Uint32Array(4)).join('-');
      peer=new Peer(host ? prefix+code : guestID, {secure:true});
      peer.on('open', () => {
        if(id!==epoch) return;
        if(!host) {
          // A second tab on the same origin can stay on this machine.
          if(localChannel(code,id,guestID)) bus.postMessage({kind:'knock',guestID});
          timer=setTimeout(()=>{
            if(id!==epoch || channel) return;
            if(bus) {bus.close();bus=null;}
            attach(peer.connect(prefix+code,{reliable:true,serialization:'json'}),id);
          },400);
          return;
        }
        clearTimeout(timeout);
        localChannel(code,id,null);
        view('Передай код другу. Ждём второго игрока…');
        add('strong',code);
        button('Скопировать код',async e=>{
          const el=e.currentTarget;
          try {await navigator.clipboard.writeText(code);el.textContent='Скопировано';}
          catch {el.textContent='Выдели код мышью';}
        });
        button('Отмена', lobby);
      });
      peer.on('connection', c=>{if(host)attach(c,id);else c.close();});
      peer.on('error', err => {
        if(id!==epoch || (joined && err.type==='network')) return;
        fail(err.type==='peer-unavailable' ? 'Комната не найдена. Проверь код и попробуй снова.' :
          err.type==='unavailable-id' ? 'Код уже занят. Создай комнату ещё раз.' :
          'Нет связи с сервером комнат. Попробуй другую сеть.');
      });
      peer.on('disconnected',()=>{if(id===epoch && !joined)fail('Сервер комнат отключился.');});
    } catch { if(id===epoch)fail('Не удалось запустить онлайн. Проверь доступ к PeerJS.'); }
  }
  window.heresyLobby = n => {choice=n;lobby();};
  window.heresyPoll = () => setup;
  window.heresyLeave = back;
  // Reliable, ordered WebRTC stream. Neither peer advances without both inputs.
  window.heresyStep = mask => {
    if (!joined || !channel?.open) {
      if (box.hidden) fail('Связь с соперником прервалась.');
      return -1;
    }
    if (performance.now()-last>20000 && !queue.length) {
      fail('Соперник перестал отвечать.');return -1;
    }
    if(sent-received>=6 && !queue.length) return 0;
    try {channel.send(mask);} catch {fail('Соединение прервано.');return -1;}
    next.push(mask);sent++;
    if(!queue.length) return 1;
    received++;
    const mine=next.shift(), other=queue.shift();
    return 2 + (host ? mine+2048*other : other+2048*mine);
  };
  window.addEventListener('pagehide',stop);
  for(const key of ['keydown','keyup','keypress']){
    window.addEventListener(key, e=>{
      if(box.hidden)return;
      if(e.key==='Escape'){if(key==='keydown')back();e.preventDefault();}
      else if(e.target.tagName==='INPUT' && e.key==='Enter' && key==='keydown') e.target.onkeydown(e);
      e.stopImmediatePropagation();
    },true);
  }
})();
