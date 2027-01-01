// Les filtres et les deux calculateurs fonctionnent entièrement dans le navigateur.
(() => {
  const box = document.querySelector('[data-filters]');
  if (!box) return;
  const results = [...document.querySelectorAll('[data-entry]')];
  const query = box.querySelector('input');
  const label = box.querySelector('[role=status]');
  const choices = [...box.querySelectorAll('button')];
  const clean = s => s.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
  const content = results.map(row => clean(row.textContent + ' ' + row.dataset.keywords));
  let category = '';
  const apply = () => {
    const words = clean(query.value).split(' ');
    let count = 0;
    results.forEach((row,i) => {
      row.hidden = !!(category && category !== row.dataset.entry) || !words.every(w => content[i].includes(w));
      if (!row.hidden) count++;
    });
    document.querySelectorAll('[data-section]').forEach(s => {s.hidden = !s.querySelector('[data-entry]:not([hidden])')});
    choices.forEach(button => button.setAttribute('aria-pressed',String(button.value === category)));
    label.textContent = count ? count+' article'+(count > 1 ? 's' : '') : 'Aucun résultat. Essaie un autre mot ou sélectionne « Tout ».';
  };
  choices.forEach(button => button.addEventListener('click',() => {
    category = button.value;
    if (!category) query.value='';
    apply();
  }));
  query.addEventListener('input',apply);
  box.hidden=false;
  apply();
})();
(() => {
  const form=document.querySelector('[data-tool]');
  if (!form) return;
  const find=name=>form.querySelector('[name="'+name+'"]');
  const output=form.querySelector('output');
  const error=form.querySelector('[role=status]');
  const decimal=(s,min,max,places=3)=>{
    const text=String(s).trim().replace(',','.');
    if (!/^(?:\d+(?:\.\d+)?|\.\d+)$/.test(text) || (text.split('.')[1]||'').length>places) return NaN;
    const value=Number(text);
    return value>=min && value<=max ? value : NaN;
  };
  const display=(n,d=2)=>n.toLocaleString('fr-FR',{maximumFractionDigits:d});
  const pad=n=>String(n).padStart(2,'0');
  const clock=(secs,long=false)=>{
    const s=Math.round(secs);
    return (long?Math.floor(s/3600)+':'+pad(Math.floor(s/60)%60):Math.floor(s/60))+':'+pad(s%60);
  };
  let render;
  const refresh=()=>{
    try {
      render();
      error.textContent='';
      output.hidden=false;
    } catch (e) {
      output.hidden=true;
      error.textContent=e.message;
    }
  };
  if (form.dataset.tool==='pace') {
    const mode=find('mode');
    const sync=()=>{
      form.querySelectorAll('[data-for]').forEach(row=>{row.hidden=row.dataset.for!==mode.value});
      refresh();
    };
    render=()=>{
      const km=decimal(find('km').value,.001,1000,4);
      if(!Number.isFinite(km)) throw Error('Saisis une distance de 0,001 à 1 000 km.');
      const number=(key,max)=>decimal(find(key).value,0,max,0);
      let secs;
      if(mode.value==='time') {
        secs=number('hours',999)*3600+number('minutes',59)*60+number('seconds',59);
        if(!secs) throw Error('Vérifie la durée. Les minutes et les secondes vont de 0 à 59, avec un temps total positif.');
      } else {
        const pace=number('paceMin',999)+number('paceSec',59)/60;
        if(!pace) throw Error('Indique une allure positive et des secondes de 0 à 59.');
        secs=pace*60*km;
      }
      if(secs<.5 || secs/km<.5) throw Error('La durée ou l’allure est trop courte pour être affichée en secondes.');
      const per=secs/km;
      const units=[clock(per),display(3600/per,3),clock(secs,true)];
      form.querySelectorAll('[data-num]').forEach((el,i)=>{el.textContent=units[i]});
      form.querySelectorAll('[data-pass]').forEach(el=>{el.textContent=clock(Number(el.dataset.pass)*per,true)});
    };
    mode.addEventListener('change',sync);
    form.querySelectorAll('[data-km]').forEach(b=>b.onclick=()=>{find('km').value=b.dataset.km;refresh()});
    form.onreset=()=>requestAnimationFrame(sync);
    sync();
  } else {
    const rows=form.querySelector('.series');
    const add=form.querySelector('[data-add-row]');
    const sample=rows.firstElementChild.cloneNode(true);
    function labels(){
      const n=rows.children.length;
      [...rows.children].forEach((r,i)=>{
        r.querySelector('span').textContent=i+1;
        r.querySelector('[name=weight]').setAttribute('aria-label','Charge en kg, série '+(i+1));
        r.querySelector('[name=reps]').setAttribute('aria-label','Répétitions, série '+(i+1));
        r.querySelector('button').setAttribute('aria-label','Retirer la série '+(i+1));
        r.querySelector('button').disabled=n===1;
      });
      add.disabled=n>=30;
    }
    const original=rows.cloneNode(true);
    form.onreset=()=>{rows.replaceChildren(...original.cloneNode(true).children);labels();requestAnimationFrame(refresh)};
    render=()=>{
      let volume=0,total=0;
      [...rows.children].forEach((r,i)=>{
        const weight=decimal(r.querySelector('[name=weight]').value,0,5000);
        const reps=decimal(r.querySelector('[name=reps]').value,1,10000,0);
        if(!Number.isFinite(weight+reps)) throw Error('Série '+(i+1)+' · Charge de 0 à 5 000 kg et nombre entier de répétitions de 1 à 10 000.');
        volume+=Math.round(weight*1000)*reps;
        total+=reps;
      });
      const nums=[display(volume/1000,3),display(total),String(rows.children.length)];
      form.querySelectorAll('[data-num]').forEach((el,i)=>{el.textContent=nums[i]});
    };
    add.onclick=()=>{
      if(rows.children.length>=30)return;
      const r=sample.cloneNode(true);
      for(const field of ['weight','reps']) r.querySelector('[name='+field+']').value=rows.lastElementChild.querySelector('[name='+field+']').value;
      rows.append(r);labels();refresh();r.querySelector('input').select();
    };
    rows.addEventListener('click',e=>{
      const b=e.target.closest('button');
      if(!b||rows.children.length<=1)return;
      const r=b.closest('.serie'),next=r.nextElementSibling||r.previousElementSibling;
      r.remove();labels();refresh();next.querySelector('input').focus();
    });
    labels();refresh();
  }
  form.oninput=refresh;
  form.onsubmit=e=>{e.preventDefault();refresh()};
  form.hidden=false;
})();
