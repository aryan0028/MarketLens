// MARKETLENS — Main JavaScript

// Export globals immediately so they are available to other scripts
window.Auth = null;
window.ChartUtils = null;
window.fmt = null;
window.showToast = null;

const TICKER_DATA = [
  {sym:'RELIANCE',price:'2,541.30',chg:'+1.24%',up:true},{sym:'TCS',price:'3,812.55',chg:'+0.67%',up:true},
  {sym:'INFY',price:'1,456.20',chg:'-0.34%',up:false},{sym:'HDFCBANK',price:'1,678.90',chg:'+0.89%',up:true},
  {sym:'ICICIBANK',price:'1,123.45',chg:'+1.12%',up:true},{sym:'WIPRO',price:'478.30',chg:'+0.56%',up:true},
  {sym:'BAJFINANCE',price:'7,123.80',chg:'-0.87%',up:false},{sym:'NIFTY50',price:'24,856.40',chg:'+0.84%',up:true},
  {sym:'SENSEX',price:'81,543.22',chg:'+0.76%',up:true},{sym:'GOLD',price:'71,240',chg:'+0.45%',up:true},
  {sym:'USD/INR',price:'83.42',chg:'-0.12%',up:false},{sym:'CRUDE',price:'78.32',chg:'-1.05%',up:false},
  {sym:'MARUTI',price:'12,340.50',chg:'+0.34%',up:true},{sym:'TATAMOTORS',price:'956.70',chg:'+2.14%',up:true},
  {sym:'SBIN',price:'812.40',chg:'+1.45%',up:true},{sym:'HINDUNILVR',price:'2,234.10',chg:'-0.21%',up:false},
];

function buildTicker() {
  const wrap = document.getElementById('tickerWrap');
  if (!wrap) return;
  const items = [...TICKER_DATA,...TICKER_DATA];
  wrap.innerHTML = items.map(t=>`
    <div class="ticker-item">
      <span class="sym">${t.sym}</span>
      <span>${t.price}</span>
      <span class="${t.up?'up':'down'}">${t.up?'▲':'▼'} ${t.chg}</span>
    </div>`).join('');
}

function showToast(message, type='info', duration=3500) {
  let container = document.getElementById('toast-container');
  if (!container) { container=document.createElement('div'); container.id='toast-container'; document.body.appendChild(container); }
  const icons={success:'✅',error:'❌',info:'ℹ️',warning:'⚠️'};
  const toast=document.createElement('div');
  toast.className=`toast ${type}`;
  toast.innerHTML=`<span>${icons[type]||'📢'}</span><span>${message}</span>`;
  container.appendChild(toast);
  setTimeout(()=>{toast.style.opacity='0';toast.style.transform='translateX(100%)';toast.style.transition='0.3s ease';setTimeout(()=>toast.remove(),300);},duration);
}

const Auth = {
  getUser(){try{return JSON.parse(localStorage.getItem('marketlens_user'));}catch{return null;}},
  setUser(user){localStorage.setItem('marketlens_user',JSON.stringify(user));},
  async logout(){
    try { await fetch('/api/auth/logout', {method: 'POST'}); } catch(e) {}
    localStorage.removeItem('marketlens_user');
    window.location.href='/';
  },
  isLoggedIn(){return !!this.getUser();},
  getPlan(){const u=this.getUser();return u?u.plan:'free';},
  canAccess(feature){
    const plan=this.getPlan();
    const access={
      free:['insights','news','watchlist','basic_charts'],
      pro:['insights','news','watchlist','basic_charts','research','valuation','montecarlo','derivatives','screener','currency','commodities'],
      max:['insights','news','watchlist','basic_charts','research','valuation','montecarlo','derivatives','screener','currency','commodities','projections','deep_analysis','full_terminal','portfolio_risk'],
    };
    return (access[plan]||access.free).includes(feature);
  }
};

function setNavActive() {
  const path=window.location.pathname.split('/').pop()||'index.html';
  document.querySelectorAll('.nav-links a').forEach(a=>{
    const href=a.getAttribute('href');
    a.classList.toggle('active',href===path||(path===''&&href==='index.html'));
  });
}

function updateNavForAuth() {
  const user=Auth.getUser();
  const navActions=document.querySelector('.nav-actions');
  if(!navActions) return;
  if(user){
    navActions.innerHTML=`
      <a href="dashboard.html" class="btn btn-ghost">⚡ Dashboard</a>
      <div style="display:flex;align-items:center;gap:0.75rem">
        <div style="text-align:right">
          <div style="font-size:0.8rem;font-weight:600">${user.name}</div>
          <div style="font-size:0.7rem;color:var(--text-muted)">${(user.plan||'free').toUpperCase()}</div>
        </div>
        <button onclick="Auth.logout()" class="btn btn-ghost" style="padding:0.4rem 0.8rem;font-size:0.8rem">Logout</button>
      </div>`;
  }
}

function initScrollReveal() {
  const observer=new IntersectionObserver((entries)=>{
    entries.forEach(e=>{
      if(e.isIntersecting){e.target.style.opacity='1';e.target.style.transform='translateY(0)';}
    });
  },{threshold:0.1});
  document.querySelectorAll('.feature-card,.card,.step,.testimonial-card,.animate-on-scroll').forEach(el=>{
    el.style.opacity='0';el.style.transform='translateY(30px)';el.style.transition='opacity 0.6s ease,transform 0.6s ease';
    observer.observe(el);
  });
}

const ChartUtils = {
  generatePriceData(days=90,start=2400,volatility=0.015){
    const data=[];let price=start;const now=new Date();
    for(let i=days;i>=0;i--){
      const d=new Date(now);d.setDate(d.getDate()-i);
      const change=price*volatility*(Math.random()-0.47);
      price=Math.max(price+change,start*0.5);
      data.push({x:d.toISOString().split('T')[0],y:parseFloat(price.toFixed(2))});
    }
    return data;
  },
  defaultOptions(rightAxis=true){
    return {
      responsive:true,maintainAspectRatio:false,
      plugins:{
        legend:{display:false},
        tooltip:{backgroundColor:'#0d0d2b',borderColor:'rgba(93,93,245,0.3)',borderWidth:1,titleColor:'#a0a0c8',bodyColor:'#f0f0ff',padding:10}
      },
      scales:{
        x:{grid:{color:'rgba(100,100,255,0.06)'},ticks:{color:'#5a5a8a',maxTicksLimit:8,font:{size:11}}},
        y:{grid:{color:'rgba(100,100,255,0.06)'},ticks:{color:'#5a5a8a',font:{size:11}},position:rightAxis?'right':'left'}
      }
    };
  },
  gradient(ctx,color='93,93,245'){
    const g=ctx.createLinearGradient(0,0,0,300);
    g.addColorStop(0,`rgba(${color},0.3)`);g.addColorStop(1,`rgba(${color},0.0)`);return g;
  }
};

function renderLockOverlay(container,feature,planRequired='Pro') {
  const overlay=document.createElement('div');
  overlay.className='lock-overlay';
  overlay.innerHTML=`
    <div class="lock-icon">🔒</div>
    <div class="lock-text"><strong>${feature}</strong> requires <strong>${planRequired}+</strong><br><small>Upgrade your plan to unlock</small></div>
    <a href="pricing.html" class="btn btn-primary" style="margin-top:0.5rem">Upgrade Plan</a>`;
  container.style.position='relative';container.appendChild(overlay);
}

const fmt = {
  cr(n){return(n/1e7).toFixed(2)+' Cr';},
  pct(n){return(n>=0?'+':'')+n.toFixed(2)+'%';},
  price(n){return '₹'+n.toLocaleString('en-IN',{maximumFractionDigits:2});},
  int(n){return n.toLocaleString('en-IN');},
};

// Assign to window immediately
window.Auth = Auth;
window.ChartUtils = ChartUtils;
window.fmt = fmt;
window.showToast = showToast;
window.renderLockOverlay = renderLockOverlay;
window.requireAuth = requireAuth;

// Require auth guard
function requireAuth() {
  if(!Auth.isLoggedIn()){window.location.href='login.html';return false;}return true;
}

document.addEventListener('DOMContentLoaded',()=>{
  buildTicker();setNavActive();updateNavForAuth();initScrollReveal();
  if(!document.getElementById('toast-container')){const tc=document.createElement('div');tc.id='toast-container';document.body.appendChild(tc);}
  
  // Navbar scroll handler
  const navbar = document.getElementById('navbar');
  if(navbar) {
    window.addEventListener('scroll', () => {
      if(window.scrollY > 38) {
        navbar.classList.add('scrolled');
      } else {
        navbar.classList.remove('scrolled');
      }
    });
  }
});
