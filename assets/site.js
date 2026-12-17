(() => {
  const menu = document.querySelector('.menu');
  const nav = document.querySelector('#nav');
  menu.hidden = false;
  document.documentElement.classList.add('enhanced');
  const toggle = open => {
    nav.classList.toggle('open',open);
    menu.setAttribute('aria-expanded', String(open));
    menu.textContent = open ? 'Close' : 'Menu';
  };
  menu.addEventListener('click', () => toggle(!nav.classList.contains('open')));
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && nav.classList.contains('open')) { toggle(false); menu.focus(); }
  });
  const controls = document.querySelector('#filters');
  if (controls) {
    const papers = Array.from(document.querySelectorAll('.paper'));
    const search = document.querySelector('#find'), year = document.querySelector('#years');
    const topic = document.querySelector('#topics'), status = document.querySelector('#status');
    const reset = document.querySelector('#clear');
    const normalize = text => text.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g,'');
    const corpus = papers.map(p => normalize(p.textContent + ' ' + p.dataset.tags));
    function filter(){
      const tokens = normalize(search.value.trim()).split(/\s+/);
      let n=0;
      papers.forEach((p,i) => {
        const a = p.dataset;
        const visible = tokens.every(word => corpus[i].includes(word)) &&
          (!year.value || a.year === year.value) &&
          (!topic.value || a.topic.split('|').includes(topic.value)) &&
          (!status.value || a.status === status.value);
        p.hidden = !visible;
        if(visible) n++;
      });
      reset.hidden = !(year.value || topic.value || status.value || search.value);
      document.getElementById('count').textContent = n ? n + (n === 1 ? ' paper' : ' papers') : 'No matching papers. Try fewer filters.';
    }
    function clear(){[search,year,topic,status].forEach(f => f.value=''); filter();}
    controls.hidden = false;
    controls.addEventListener('input',filter);
    controls.addEventListener('change',filter);
    reset.addEventListener('click', () => { clear(); search.focus(); });
    function follow(){
      const entry=document.getElementById(location.hash.slice(1));
      if (entry && entry.classList.contains('paper')) {
        if (entry.hidden) clear();
        entry.scrollIntoView({block:'start'});
      }
    }
    document.querySelectorAll('.cite-guide a').forEach(a=>a.addEventListener('click',clear));
    window.addEventListener('hashchange',follow);
    filter();
    if (location.hash) requestAnimationFrame(follow);
  }
  const form = document.querySelector('#suggestion');
  if (form) {
    form.hidden=false;
    const msg = document.getElementById('form-status');
    const content = () => {
      const f=new FormData(form);
      return ['Title: '+f.get('paper'),'Authors: '+f.get('authors'),'Public link: '+f.get('url'),'Connection to FML: '+f.get('description')].join('\n\n');
    };
    form.addEventListener('submit',event=>{
      event.preventDefault();
      msg.textContent='Send the draft in your mail app. If no draft opens, copy the text and email it to the address below.';
      location.href='mailto:'+form.dataset.destination+'?subject=FML%20paper%20suggestion&body='+encodeURIComponent(content());
    });
    document.getElementById('copy-note').addEventListener('click',async()=>{
      if(!form.reportValidity()) return;
      try {await navigator.clipboard.writeText(content());msg.textContent='Copied. Please send the text to the address below.';}
      catch {const area=document.createElement('textarea');area.readOnly=true;area.value=content();msg.replaceChildren(area);area.select();}
    });
  }
})();
