const $=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)]
const root=document.body.dataset.root, params=new URLSearchParams(location.search)
const theme=()=>document.documentElement.classList.toggle('light')
try{if(localStorage.getItem('timeline-theme')==='light')theme()}catch{}
$('#theme').onclick=()=>{let light=theme();try{localStorage.setItem('timeline-theme',light?'light':'dark')}catch{}}
$('#focus')?.addEventListener('click',e=>{e.target.textContent=document.body.classList.toggle('focus')?'Exit read mode':'Read mode'})
$('#print')?.addEventListener('click',()=>window.print())
for(let a of all('.copy'))a.onclick=async e=>{
 try{await navigator.clipboard.writeText(a.href);a.textContent='Copied';setTimeout(()=>a.textContent='Copy link',1800)}catch{location.hash=a.hash}
}
if($('#editions')){
 const modes=all('[data-view]'), year=$('#year'),month=$('#month')
 let view=modes.some(b=>b.dataset.view===params.get('view'))?params.get('view'):'timeline'
 year.value=params.get('year')||'';month.value=params.get('month')||''
 function refresh(){
  for(let b of modes)b.setAttribute('aria-pressed',b.dataset.view===view)
  $('#editions').className=view
  $('#editions').hidden=view==='calendar';$('#months').hidden=view!=='calendar'
  const matches=(y,m)=>(!year.value||y==year.value)&&(!month.value||Number(m)===Number(month.value))
  let shown=0
  for(let el of all('.card')){el.hidden=!matches(...el.dataset.date.split('-'));if(!el.hidden)shown++}
  for(let el of all('.month'))el.hidden=!matches(el.dataset.year,el.dataset.month)
  $('#count').textContent=shown+' issue'+(shown===1?'':'s')
  const query=new URLSearchParams({view});if(year.value)query.set('year',year.value);if(month.value)query.set('month',month.value)
  history.replaceState(null,'','?'+query)
  all('nav a').forEach(a=>{if(a.pathname===location.pathname)a.toggleAttribute('data-active',a.search.includes('calendar')===(view==='calendar'))})
 }
 for(let b of modes)b.onclick=()=>{view=b.dataset.view;refresh()}
 year.onchange=month.onchange=refresh;refresh()
}

$('#table-filter')?.addEventListener('input',e=>{
 const term=e.target.value.trim().toLowerCase()
 let n=0
 for(const row of all('tbody tr')){row.hidden=!row.textContent.toLowerCase().includes(term);if(!row.hidden)n++}
 $('#matches').textContent=n+' matching entries'
})
